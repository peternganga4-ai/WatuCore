// Run from frontend/: node --test 'src/**/*.test.js'  (Node's built-in runner, no packages)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { sectionResult, visibleTabs } from './profileSections.js';

test('a loaded section keeps its rows', () => {
  assert.deepEqual(sectionResult({ status: 'fulfilled', value: [1, 2] }), { rows: [1, 2], allowed: true });
  assert.deepEqual(sectionResult({ status: 'fulfilled', value: null }), { rows: [], allowed: true });
});

test('a section the role may not read is hidden, not fatal', () => {
  assert.deepEqual(sectionResult({ status: 'rejected', reason: { status: 403 } }), { rows: [], allowed: false });
});

test('other failures still fail the profile', () => {
  for (const status of [0, 404, 500]) {
    assert.throws(() => sectionResult({ status: 'rejected', reason: { status } }), (e) => e.status === status);
  }
});

test('refused sections drop their tabs only', () => {
  const tabs = [{ value: 'overview' }, { value: 'attendance' }, { value: 'leave' }, { value: 'documents' }];
  const shown = visibleTabs(tabs, { attendance: false, leave: true }).map((t) => t.value);
  assert.deepEqual(shown, ['overview', 'leave', 'documents']);
  assert.equal(visibleTabs(tabs).length, 4);
});
