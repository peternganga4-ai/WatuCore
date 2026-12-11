// Run from frontend/: node --test 'src/**/*.test.js'  (Node's built-in runner, no packages)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { auditLogDetailPath, auditLogsParams } from './auditRequests.js';

test('the list sends only page, perPage, q and action', () => {
  const params = auditLogsParams({ page: 2, perPage: 25, q: ' Jane ', action: 'attendance.',
    organisationId: 9, companyId: 9, actorId: 3, sort: 'asc' });
  assert.deepEqual(params, { page: 2, perPage: 25, q: 'Jane', action: 'attendance.' });
});

test('empty or invalid filters are left out', () => {
  assert.deepEqual(auditLogsParams(), {});
  assert.deepEqual(auditLogsParams({ page: 0, perPage: -1, q: '   ', action: '' }), {});
  assert.deepEqual(auditLogsParams({ page: '2', perPage: 1.5, q: 5, action: null }), {});
});

test('the detail path is built from a positive whole-number id', () => {
  assert.equal(auditLogDetailPath(42), '/admin/audit-logs/42');
  assert.equal(auditLogDetailPath('42'), '/admin/audit-logs/42');
});

test('any other id is refused before a request is made', () => {
  for (const id of [0, -1, 1.5, NaN, '', '4a', '../users', '1/2', null, undefined, {}]) {
    assert.throws(() => auditLogDetailPath(id), TypeError, String(id));
  }
});
