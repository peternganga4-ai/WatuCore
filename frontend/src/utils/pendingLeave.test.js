// Run from frontend/: node --test 'src/**/*.test.js'  (Node's built-in runner, no packages)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { canSeePendingLeave, crossesLeavePage, pendingCount } from './pendingLeave.js';

test('only leave approvers have a pending queue', () => {
  assert.equal(canSeePendingLeave(['leave:approve']), true);
  assert.equal(canSeePendingLeave(['leave:manage', 'payroll:view']), true);
  assert.equal(canSeePendingLeave(['leave:apply_self']), false);
  assert.equal(canSeePendingLeave(undefined), false);
});

test('the count refreshes only when entering or leaving the leave page', () => {
  assert.equal(crossesLeavePage('/app/dashboard', '/app/leave'), true);
  assert.equal(crossesLeavePage('/app/leave', '/app/employees'), true);
  assert.equal(crossesLeavePage('/app/dashboard', '/app/payroll'), false);
});

test('the badge counts the real pending requests; zero or bad data shows nothing', () => {
  assert.equal(pendingCount([{ id: 1 }, { id: 2 }, { id: 3 }]), 3);
  assert.equal(pendingCount([]), 0);
  assert.equal(pendingCount(null), 0);
  assert.equal(pendingCount({ items: [] }), 0);
});
