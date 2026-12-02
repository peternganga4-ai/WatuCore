// Run from frontend/: node --test 'src/**/*.test.js'  (Node's built-in runner, no packages)
// The self-service screens and the notification links that point at them.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { canAccess, NAV_BY_ROLE } from './permissions.js';

const TENANT_ROLES = ['hr_manager', 'company_admin', 'dept_manager', 'payroll_officer', 'employee'];
const navLinks = (role) => NAV_BY_ROLE[role].flatMap((group) => group.items.map((item) => item.to));

test('every tenant role can open and find My Documents', () => {
  for (const role of TENANT_ROLES) {
    assert.equal(canAccess(role, '/app/documents'), true, role);
    assert.ok(navLinks(role).includes('/app/documents'), role);
  }
});

test('the HR requests desk is for HR managers and company admins only', () => {
  for (const role of ['hr_manager', 'company_admin']) {
    assert.equal(canAccess(role, '/app/requests'), true, role);
    assert.ok(navLinks(role).includes('/app/requests'), role);
  }
  for (const role of ['dept_manager', 'payroll_officer', 'employee']) {
    assert.equal(canAccess(role, '/app/requests'), false, role);
    assert.ok(!navLinks(role).includes('/app/requests'), role);
  }
});

test('workflow notification links open for the people who receive them', () => {
  // Document requests/reviews -> /app/documents; uploads and change requests -> /app/requests;
  // corrections -> /app/attendance; comments and replies -> /app/announcements.
  for (const role of TENANT_ROLES) {
    assert.equal(canAccess(role, '/app/announcements'), true, role);
    assert.equal(canAccess(role, '/app/profile'), true, role);
  }
  for (const role of ['hr_manager', 'company_admin', 'dept_manager', 'employee']) {
    assert.equal(canAccess(role, '/app/attendance'), true, role);
  }
});
