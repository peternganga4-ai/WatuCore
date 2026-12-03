// Run from frontend/: node --test 'src/**/*.test.js'  (Node's built-in runner, no packages)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { loadEmployeeDocuments } from './employeeDocuments.js';

const failing = (status) => async () => { throw { status, message: `status ${status}` }; };

test('documents the account may read are returned as loaded', async () => {
  assert.deepEqual(await loadEmployeeDocuments(async () => [{ id: 1 }]),
    { restricted: false, documents: [{ id: 1 }] });
  assert.deepEqual(await loadEmployeeDocuments(async () => null), { restricted: false, documents: [] });
});

test('the deliberate 404 (and a 403) mean restricted, not a failure', async () => {
  for (const status of [404, 403]) {
    assert.deepEqual(await loadEmployeeDocuments(failing(status)), { restricted: true, documents: [] });
  }
});

test('unexpected failures still reach the error state', async () => {
  for (const status of [0, 401, 500, 503]) {
    await assert.rejects(loadEmployeeDocuments(failing(status)), (e) => e.status === status);
  }
  await assert.rejects(loadEmployeeDocuments(async () => { throw new TypeError('bad payload'); }),
    TypeError);
});
