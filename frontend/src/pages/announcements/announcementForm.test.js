// Run from frontend/: node --test 'src/**/*.test.js'  (Node's built-in runner, no packages)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  ROLE_OPTIONS, STATUS_TONES, audienceLabel, emptyForm, formFromAnnouncement, toPayload,
  todayIso, validateAnnouncement,
} from './announcementForm.js';

const valid = { ...emptyForm(), title: 'Office closed', body: 'Friday is a holiday.' };

test('a complete everyone announcement is valid', () => {
  assert.deepEqual(validateAnnouncement(valid, '2026-11-26'), {});
});

test('targeted audiences require a target', () => {
  for (const audience of ['department', 'role', 'employee']) {
    assert.ok(validateAnnouncement({ ...valid, audience }).audienceRef, audience);
  }
  assert.ok(validateAnnouncement({ ...valid, audience: 'role', audienceRef: 'super_admin' }).audienceRef);
  assert.deepEqual(validateAnnouncement({ ...valid, audience: 'role', audienceRef: 'dept_manager' }), {});
  assert.ok(validateAnnouncement({ ...valid, audience: 'everyone' }).audience);
});

test('title, body and past expiry dates are rejected', () => {
  const stale = { ...valid, title: 'x', body: '', expiresOn: '2026-11-25' };
  const errors = validateAnnouncement(stale, '2026-11-26');
  assert.deepEqual(Object.keys(errors).sort(), ['body', 'expiresOn', 'title']);
  assert.deepEqual(validateAnnouncement({ ...valid, expiresOn: '2026-11-26' }, '2026-11-26'), {});
});

test('payloads never send a target for everyone and carry the draft/publish choice', () => {
  const stale = { ...valid, audience: 'all', audienceRef: '7' };
  assert.equal(toPayload(stale, { publish: false }).audienceRef, null);
  assert.equal(toPayload(stale, { publish: false }).publish, false);
  const dept = toPayload({ ...valid, audience: 'department', audienceRef: 3 }, { publish: true });
  assert.deepEqual([dept.audienceRef, dept.publish, dept.expiresOn], ['3', true, null]);
  assert.equal('publish' in toPayload(valid), false); // edits never change publication
});

test('editing starts from the stored announcement', () => {
  const form = formFromAnnouncement({ title: 'T', body: 'B', audience: 'role', audienceRef: 'employee' });
  assert.equal(form.audienceRef, 'employee');
  assert.equal(form.expiresOn, '');
});

test('audience labels name the target from tenant lookups', () => {
  const lookups = { departments: [{ id: 3, name: 'Ops' }], employees: [{ id: 9, name: 'Amina' }] };
  assert.equal(audienceLabel({ audience: 'all' }, lookups), 'Everyone');
  assert.equal(audienceLabel({ audience: 'department', audienceRef: '3' }, lookups), 'Department: Ops');
  assert.equal(audienceLabel({ audience: 'employee', audienceRef: '9' }, lookups), 'Employee: Amina');
  assert.match(audienceLabel({ audience: 'role', audienceRef: 'hr_manager' }), /^Role: /);
});

test('roles exclude the platform operator and statuses have badge tones', () => {
  assert.ok(!ROLE_OPTIONS.some((r) => r.value === 'super_admin'));
  for (const status of ['Draft', 'Published', 'Expired']) assert.ok(STATUS_TONES[status], status);
  assert.match(todayIso(new Date(2026, 0, 5)), /^2026-01-05$/);
});

test('engagement settings travel with the payload and default to open, no acknowledgement', () => {
  assert.deepEqual([toPayload(valid).interactionsEnabled, toPayload(valid).requiresAcknowledgement],
    [true, false]);
  const edited = formFromAnnouncement({ title: 't', interactionsEnabled: false,
    requiresAcknowledgement: true });
  assert.deepEqual([edited.interactionsEnabled, edited.requiresAcknowledgement], [false, true]);
});
