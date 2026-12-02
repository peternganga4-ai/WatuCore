// Run from frontend/: node --test 'src/**/*.test.js'  (Node's built-in runner, no packages)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { announceDelivery } from './invitationDelivery.js';

function toastSpy() {
  const calls = { success: [], warning: [] };
  return { calls, success: (...a) => calls.success.push(a), warning: (...a) => calls.warning.push(a) };
}

test('success is reported only when the email was sent', () => {
  const toast = toastSpy();
  announceDelivery(toast, { delivery: 'sent', message: 'emailed' }, 'a@b.test');
  assert.deepEqual(toast.calls, { success: [['emailed']], warning: [] });
});

test('an invitation that was only logged is a warning', () => {
  const toast = toastSpy();
  announceDelivery(toast, { delivery: 'logged', message: 'NOT emailed' }, 'a@b.test');
  assert.deepEqual(toast.calls, { success: [], warning: [['NOT emailed', 'Email not sent']] });
});
