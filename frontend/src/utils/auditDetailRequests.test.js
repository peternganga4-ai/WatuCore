// Run from frontend/: node --test 'src/**/*.test.js'  (Node's built-in runner, no packages)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  CLOSED, createDetailController, detailBodyView,
} from './auditDetailState.js';

// The popup's request lifecycle: newest request wins; close and dispose make replies stale.
const DAY = { checkIn: '08:00', checkOut: '17:00', status: 'Present', hours: 9,
  overtime: 1, lateMin: 0, source: 'web', note: null };
const ROW = { id: 7, actor: 'Jane', actorId: 3, role: 'hr_manager', action: 'attendance.manual_entry',
  resource: 'attendance', resourceId: '55', summary: 'Manual entry', ip: '10.0.0.9',
  status: 'success', time: '2026-12-01T08:00:00Z' };
const reply = (details, id = ROW.id) => ({ ...ROW, id, details, meta: { token: 'x' }, userAgent: 'UA' });

/** A controller whose fetches resolve only when the test says so. */
function harness() {
  const states = [];
  const pending = new Map();
  const fetch = (id) => new Promise((resolve, reject) => pending.set(id, { resolve, reject }));
  const controller = createDetailController(fetch, (state) => states.push(state));
  return { controller, pending, last: () => states.at(-1) };
}

test('errors keep the API message and offer the same row for retry', async () => {
  const { controller, pending, last } = harness();
  const opened = controller.open(ROW);
  await Promise.resolve();
  pending.get(7).reject({ status: 404, message: 'That audit entry could not be found.' });
  await opened;
  assert.deepEqual([last().status, last().row, last().error],
    ['error', ROW, 'That audit entry could not be found.']);
  assert.equal(detailBodyView(last()), 'error');
});

test('closing clears the entry, and a reply arriving afterwards is ignored', async () => {
  const { controller, pending, last } = harness();
  const opened = controller.open(ROW);
  await Promise.resolve();
  controller.close();
  assert.equal(last(), CLOSED);
  pending.get(7).resolve(reply({ before: null, after: DAY }));
  await opened;
  assert.equal(last(), CLOSED);
});

test('a slow reply for an earlier entry cannot replace the newer one', async () => {
  const { controller, pending, last } = harness();
  const first = controller.open(ROW);
  await Promise.resolve();
  const second = controller.open({ ...ROW, id: 8, summary: 'Second' });
  await Promise.resolve();
  pending.get(8).resolve(reply(null, 8));
  await second;
  pending.get(7).resolve(reply({ before: null, after: DAY }));
  await first;
  assert.deepEqual([last().status, last().entry.id, last().row.summary], ['ready', 8, 'Second']);
});

test('retry asks again for the same entry; dispose makes replies stale', async () => {
  const { controller, pending, last } = harness();
  const opened = controller.open(ROW);
  await Promise.resolve();
  pending.get(7).reject(new Error('Network request failed'));
  await opened;
  const retried = controller.retry();
  assert.equal(last().status, 'loading');
  await Promise.resolve();
  controller.dispose();
  pending.get(7).resolve(reply(null));
  await retried;
  assert.equal(last().status, 'loading');
});
