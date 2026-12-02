// Run from frontend/: node --test 'src/**/*.test.js'  (Node's built-in runner, no packages)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { canReplace, fileSize, openRequests } from './documentDisplay.js';

const categories = [{ id: 1, employeeUploadable: true }, { id: 2, employeeUploadable: false }];

test('replace is offered only for own pending or rejected uploadable documents', () => {
  assert.equal(canReplace({ categoryId: 1, status: 'Uploaded' }, categories), true);
  assert.equal(canReplace({ categoryId: 1, status: 'Rejected' }, categories), true);
  assert.equal(canReplace({ categoryId: 1, status: 'Approved' }, categories), false);
  assert.equal(canReplace({ categoryId: 2, status: 'Rejected' }, categories), false);
});

test('open requests exclude answered ones and sort by due date', () => {
  const rows = [{ id: 1, status: 'Requested', dueDate: null },
    { id: 2, status: 'Submitted', dueDate: '2026-01-01' },
    { id: 3, status: 'Requested', dueDate: '2026-12-01' }];
  assert.deepEqual(openRequests(rows).map((r) => r.id), [3, 1]);
});

test('file sizes read naturally', () => {
  assert.equal(fileSize(512), '512 B');
  assert.equal(fileSize(2048), '2 KB');
  assert.equal(fileSize(3 * 1024 * 1024), '3.0 MB');
  assert.equal(fileSize(undefined), '—');
});
