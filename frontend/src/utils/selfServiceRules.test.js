// Run from frontend/: node --test 'src/**/*.test.js'  (Node's built-in runner, no packages)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { correctionErrors, documentFileError, toThreads } from './selfServiceRules.js';

test('document files mirror the API allow-list and size limit', () => {
  assert.equal(documentFileError({ name: 'cv.pdf', size: 10 }), null);
  assert.match(documentFileError({ name: 'run.exe', size: 10 }), /Only PDF/);
  assert.match(documentFileError({ name: 'noextension', size: 10 }), /Only PDF/);
  assert.match(documentFileError({ name: 'big.pdf', size: 10 }, 5), /larger/);
  assert.match(documentFileError(null), /Choose/);
});

test('correction forms require the times each kind needs', () => {
  const base = { reason: 'Forgot my card' };
  assert.ok(correctionErrors({ ...base, kind: 'missed_clock_in' }).checkIn);
  assert.ok(correctionErrors({ ...base, kind: 'missed_clock_out' }).checkOut);
  assert.ok(correctionErrors({ ...base, kind: 'wrong_time' }).checkIn);
  assert.deepEqual(correctionErrors({ ...base, kind: 'technical_failure' }), {});
  const backwards = correctionErrors({ ...base, kind: 'wrong_time', checkIn: '09:00',
    checkOut: '08:00' });
  assert.ok(backwards.checkOut);
  assert.ok(correctionErrors({ kind: 'other', reason: 'no' }).reason);
});

test('comments group into threads with their replies', () => {
  const threads = toThreads([{ id: 1, parentId: null }, { id: 2, parentId: 1 },
    { id: 3, parentId: null }, { id: 4, parentId: 99 }]);
  assert.deepEqual(threads.map((t) => [t.id, t.replies.map((r) => r.id)]), [[1, [2]], [3, []]]);
});

test('profile photos must be PNG or JPEG up to 2 MB', async () => {
  const { photoFileError } = await import('./selfServiceRules.js');
  assert.equal(photoFileError({ type: 'image/png', size: 1000 }), null);
  assert.match(photoFileError({ type: 'application/pdf', size: 1000 }), /PNG or JPEG/);
  assert.match(photoFileError({ type: 'image/jpeg', size: 3 * 1024 * 1024 }), /2 MB/);
});
