// Run from frontend/: node --test 'src/**/*.test.js'  (Node's built-in runner, no packages)
// Route guards are UX only; these tests pin which roles reach which screen.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { canAccess, homePath, landingPath, NAV_BY_ROLE } from './permissions.js';

const TENANT_ROLES = ['hr_manager', 'company_admin', 'dept_manager', 'payroll_officer', 'employee'];
const navLinks = (role) => NAV_BY_ROLE[role].flatMap((group) => group.items.map((item) => item.to));

test('every tenant role can open its personal payslips', () => {
  for (const role of TENANT_ROLES) assert.equal(canAccess(role, '/app/payslips'), true, role);
});

test('the platform operator has no personal payslip area', () => {
  assert.equal(canAccess('super_admin', '/app/payslips'), false);
  assert.equal(canAccess(undefined, '/app/payslips'), false);
});

test('payroll management access is unchanged', () => {
  assert.equal(canAccess('dept_manager', '/app/payroll'), false);
  for (const role of ['hr_manager', 'company_admin', 'payroll_officer', 'employee']) {
    assert.equal(canAccess(role, '/app/payroll'), true, role);
  }
  assert.equal(canAccess('super_admin', '/app/payroll'), false);
});

test('other restricted areas keep their existing rules', () => {
  assert.equal(canAccess('employee', '/app/employees'), false);
  assert.equal(canAccess('dept_manager', '/app/settings'), false);
  assert.equal(canAccess('hr_manager', '/app/users'), false);
  assert.equal(canAccess('company_admin', '/app/users'), true);
  assert.equal(canAccess('employee', '/app/payslips/extra'), true); // same prefix rule as every route
});

test('payslip notification links resolve to a page each recipient may open', () => {
  // Payslip notices link to /app/payslips; approver/preparer notices to /app/payroll.
  for (const role of TENANT_ROLES) assert.equal(canAccess(role, '/app/payslips'), true, role);
  for (const role of ['hr_manager', 'company_admin', 'payroll_officer']) {
    assert.equal(canAccess(role, '/app/payroll'), true, role);
  }
});

test('the sidebar offers My Payslips to every tenant role', () => {
  for (const role of ['hr_manager', 'company_admin', 'dept_manager', 'payroll_officer']) {
    assert.ok(navLinks(role).includes('/app/payslips'), role);
  }
  assert.ok(navLinks('employee').includes('/app/payroll')); // employees keep their existing entry
  assert.ok(!navLinks('dept_manager').includes('/app/payroll'));
});

test('account notification links open for the roles that receive them', () => {
  // Profile notices (role, link, unlink, password reset) reach any tenant role.
  for (const role of TENANT_ROLES) assert.equal(canAccess(role, '/app/profile'), true, role);
  // Invitation-accepted notices go to user managers (company admins) only.
  assert.equal(canAccess('company_admin', '/app/users'), true);
  // Deactivation notices go to HR, company admins and direct managers.
  for (const role of ['hr_manager', 'company_admin', 'dept_manager']) {
    assert.equal(canAccess(role, '/app/employees'), true, role);
  }
});

test('every tenant role can reach announcements from the sidebar', () => {
  for (const role of TENANT_ROLES) {
    assert.equal(canAccess(role, '/app/announcements'), true, role);
    assert.ok(navLinks(role).includes('/app/announcements'), role);
  }
});

test('each role lands on a home page it may open', () => {
  assert.equal(homePath('super_admin'), '/app/platform');
  for (const role of [...TENANT_ROLES, 'super_admin']) {
    assert.equal(canAccess(role, homePath(role)), true, role);
  }
});

test('a remembered page is reused only when the new role may open it', () => {
  assert.equal(landingPath('company_admin', '/app/platform'), '/app/dashboard');
  assert.equal(landingPath('employee', '/app/payroll/runs'), '/app/payroll/runs');
  assert.equal(landingPath('employee', '/app/users'), '/app/dashboard');
  assert.equal(landingPath('super_admin', undefined), '/app/platform');
  assert.equal(landingPath('hr_manager', 'https://evil.example/app'), '/app/dashboard');
});
