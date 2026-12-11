// Run from frontend/: node --test 'src/**/*.test.js'  (Node's built-in runner, no packages)
// Route guards and the sidebar are UX only: the API checks audit:view on every request.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { ROLES } from './constants.js';
import { canAccess, NAV_BY_ROLE } from './permissions.js';

const AUDIT = '/app/audit';
const ALL_ROLES = ROLES.map((role) => role.id);
const AUDIT_ROLES = ['company_admin', 'hr_manager'];
const OTHER_ROLES = ALL_ROLES.filter((role) => !AUDIT_ROLES.includes(role));
const auditLinks = (role) => NAV_BY_ROLE[role].flatMap((group) =>
  group.items.filter((item) => item.to === AUDIT).map((item) => ({ ...item, group: group.label })));

test('company admins and HR managers may open the audit log', () => {
  for (const role of AUDIT_ROLES) {
    assert.equal(canAccess(role, AUDIT), true, role);
    assert.equal(canAccess(role, `${AUDIT}/42`), true, role);
  }
});

test('every other role, and no role at all, is refused', () => {
  assert.deepEqual(OTHER_ROLES, ['super_admin', 'dept_manager', 'payroll_officer', 'employee']);
  for (const role of [...OTHER_ROLES, undefined, null, '']) {
    assert.equal(canAccess(role, AUDIT), false, String(role));
    assert.equal(canAccess(role, `${AUDIT}/42`), false, String(role));
  }
});

test('company admins and HR managers see one Audit log link under Insights', () => {
  for (const role of AUDIT_ROLES) {
    const links = auditLinks(role);
    assert.equal(links.length, 1, role);
    assert.equal(links[0].label, 'Audit log', role);
    assert.equal(links[0].group, 'Insights', role);
  }
});

test('no other role sees the Audit log link', () => {
  for (const role of OTHER_ROLES) assert.deepEqual(auditLinks(role), [], role);
});

test('the link is shown exactly to the roles the route admits', () => {
  for (const role of ALL_ROLES) {
    assert.equal(auditLinks(role).length > 0, canAccess(role, AUDIT), role);
  }
});

test('the audit link sits after Reports and leaves the rest of Insights unchanged', () => {
  for (const role of AUDIT_ROLES) {
    const insights = NAV_BY_ROLE[role].find((group) => group.label === 'Insights');
    assert.deepEqual(insights.items.map((item) => item.to), ['/app/reports', AUDIT], role);
  }
});
