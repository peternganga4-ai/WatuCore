// Run from frontend/: node --test 'src/**/*.test.js'  (Node's built-in runner, no packages)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  changesFor, CLOSED, detailBodyView, entryFields, openFor, received,
} from './auditDetailState.js';

const DAY = { checkIn: '08:00', checkOut: '17:00', status: 'Present', hours: 9,
  overtime: 1, lateMin: 0, source: 'web', note: null };
const ROW = { id: 7, actor: 'Jane', actorId: 3, role: 'hr_manager', action: 'attendance.manual_entry',
  resource: 'attendance', resourceId: '55', summary: 'Manual entry', ip: '10.0.0.9',
  status: 'success', time: '2026-12-01T08:00:00Z' };
const reply = (details, id = ROW.id) => ({ ...ROW, id, details, meta: { token: 'x' }, userAgent: 'UA' });

test('opening shows the list row at once while the entry loads', () => {
  const state = openFor(ROW);
  assert.equal(state.status, 'loading');
  assert.equal(state.row, ROW);
  assert.equal(detailBodyView(state), 'loading');
  assert.equal(entryFields(state.row)[1].value, 'Jane');
});

test('a reply for a different entry is refused', () => {
  const state = received(openFor(ROW), reply({ before: null, after: DAY }, 8));
  assert.equal(state.status, 'error');
  assert.equal(state.entry, null);
  assert.match(state.error, /did not match/);
  assert.equal(received(openFor(ROW), null).status, 'error');
  assert.equal(received(CLOSED, reply(null)), CLOSED);
});

test('an entry without change details shows the no-details state', () => {
  for (const details of [null, undefined, {}, { after: null }]) {
    const state = received(openFor(ROW), reply(details));
    assert.equal(detailBodyView(state), 'no-details');
    assert.equal(changesFor(state), null);
  }
});

test('valid details are shown through auditDetailView', () => {
  const state = received(openFor(ROW), reply({ before: DAY, after: { ...DAY, hours: 10 } }));
  assert.equal(detailBodyView(state), 'details');
  assert.deepEqual(changesFor(state).rows.filter((r) => r.changed).map((r) => r.key), ['hours']);
});

test('only the seven approved fields are produced', () => {
  const fields = entryFields(reply({ before: null, after: DAY }));
  assert.deepEqual(fields.map((f) => f.label),
    ['Time', 'Actor', 'Role', 'Action', 'Resource', 'Summary', 'Status']);
  assert.equal(fields[2].value, 'HR Manager');
  assert.equal(fields[4].value, 'attendance');
  const shown = JSON.stringify(fields);
  for (const hidden of ['10.0.0.9', '55', 'token', 'UA', '"3"']) assert.ok(!shown.includes(hidden), hidden);
  assert.deepEqual(entryFields(null).map((f) => f.value), ['—', 'System', '—', '—', '—', '—', '—']);
});
