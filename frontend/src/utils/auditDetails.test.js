// Run from frontend/: node --test 'src/**/*.test.js'  (Node's built-in runner, no packages)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { auditDetailView, displayValue, EMPTY, SNAPSHOT_FIELDS } from './auditDetails.js';

const DAY = { checkIn: '08:00', checkOut: '17:00', status: 'Present', hours: 9,
  overtime: 1, lateMin: 0, source: 'web', note: null };
const KEYS = SNAPSHOT_FIELDS.map((field) => field.key);
const row = (view, key) => view.rows.find((r) => r.key === key);

test('null or shapeless details give nothing to show', () => {
  for (const details of [null, undefined, 'x', [], {}, { before: DAY }, { after: null }]) {
    assert.equal(auditDetailView(details), null);
  }
});

test('a new manual entry has no before values and nothing marked changed', () => {
  const view = auditDetailView({ before: null, after: DAY, reason: 'Reader failed' });
  assert.equal(view.isNew, true);
  assert.deepEqual(view.rows.map((r) => r.key), KEYS);
  assert.ok(view.rows.every((r) => r.before === null && r.changed === false));
  assert.equal(row(view, 'checkIn').after, '08:00');
  assert.equal(view.changedCount, 0);
});

test('a correction shows both snapshots with readable labels', () => {
  const view = auditDetailView({ before: DAY, after: { ...DAY, checkOut: '18:00', hours: 10 } });
  assert.equal(view.isNew, false);
  assert.deepEqual(view.rows.map((r) => r.label), ['Check-in', 'Check-out', 'Status',
    'Hours worked', 'Overtime (hours)', 'Minutes late', 'Source', 'Note']);
  assert.deepEqual([row(view, 'checkOut').before, row(view, 'checkOut').after], ['17:00', '18:00']);
});

test('only fields whose values differ are marked changed', () => {
  const view = auditDetailView({ before: DAY, after: { ...DAY, checkOut: '18:00', lateMin: 5 } });
  const changed = view.rows.filter((r) => r.changed).map((r) => r.key);
  assert.deepEqual(changed, ['checkOut', 'lateMin']);
  assert.equal(view.changedCount, 2);
  assert.equal(row(view, 'hours').changed, false);
  assert.equal(row(view, 'lateMin').before, '0'); // zero is a value, not a missing one
});

test('a reason is trimmed when present and null when missing or blank', () => {
  assert.equal(auditDetailView({ before: null, after: DAY, reason: '  Wrong times ' }).reason,
    'Wrong times');
  for (const reason of [undefined, null, '', '   ', 42, ['a']]) {
    assert.equal(auditDetailView({ before: null, after: DAY, reason }).reason, null);
  }
});

test('unknown fields are never shown', () => {
  const leaky = { ...DAY, salary: 90000, token: 'secret' };
  const view = auditDetailView({ before: leaky, after: leaky, reason: 'Fine', meta: { a: 1 } });
  assert.deepEqual(Object.keys(view), ['isNew', 'reason', 'rows', 'changedCount']);
  assert.deepEqual(view.rows.map((r) => r.key), KEYS);
  assert.ok(!JSON.stringify(view).includes('secret') && !JSON.stringify(view).includes('90000'));
});

test('missing or unusable snapshot values show a dash', () => {
  const view = auditDetailView({ before: { checkIn: '08:00' }, after: { note: '', hours: NaN } });
  assert.equal(row(view, 'checkOut').before, EMPTY);
  assert.deepEqual([row(view, 'note').after, row(view, 'hours').after], [EMPTY, EMPTY]);
  assert.equal(row(view, 'checkIn').changed, true); // '08:00' became missing
  assert.equal(row(view, 'status').changed, false); // missing on both sides
  for (const value of [undefined, null, '', true, {}, ['a'], Infinity]) {
    assert.equal(displayValue(value), EMPTY);
  }
});

test('the response is never changed', () => {
  const details = { before: { ...DAY }, after: { ...DAY, hours: 10 }, reason: ' Why ' };
  const copy = structuredClone(details);
  const frozen = Object.freeze({ ...details, before: Object.freeze(details.before),
    after: Object.freeze(details.after) });
  auditDetailView(frozen);
  auditDetailView(details);
  assert.deepEqual(details, copy);
});
