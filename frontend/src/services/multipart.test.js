// Run from frontend/: node --test 'src/**/*.test.js'  (Node's built-in runner, no packages)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { MULTIPART, uploadForm } from './multipart.js';

test('uploads declare multipart so the shared JSON default cannot apply', () => {
  assert.equal(MULTIPART.headers['Content-Type'], 'multipart/form-data');
});

test('the upload form carries the file and only non-empty fields', () => {
  const file = new Blob(['%PDF-1.4']);
  const form = uploadForm(file, { categoryId: 3, title: '', requestId: null, replaces: 7 });
  assert.deepEqual([...form.keys()], ['file', 'categoryId', 'replaces']);
  assert.equal(form.get('categoryId'), '3');
});
