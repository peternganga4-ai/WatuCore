// Run from frontend/: node --test 'src/**/*.test.js'  (Node's built-in runner, no packages)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { reactorTabs, reactorsFor, validTab } from './reactorGroups.js';

const ORDER = ['like', 'celebrate', 'support', 'insightful'];
const DATA = {
  total: 3,
  counts: { like: 2, celebrate: 0, support: 1, insightful: 0 },
  reactors: [
    { id: 3, name: 'Amina', reaction: 'support' },
    { id: 2, name: 'Brian', reaction: 'like' },
    { id: 1, name: 'Peter', reaction: 'like' },
  ],
};

test('tabs list "All" and only the reactions somebody used', () => {
  assert.deepEqual(reactorTabs(DATA, ORDER), [
    { value: 'all', count: 3 }, { value: 'like', count: 2 }, { value: 'support', count: 1 },
  ]);
  assert.deepEqual(reactorTabs(null, ORDER), [{ value: 'all', count: 0 }]);
});

test('each tab keeps the newest-first order from the API', () => {
  assert.deepEqual(reactorsFor(DATA, 'like').map((p) => p.name), ['Brian', 'Peter']);
  assert.equal(reactorsFor(DATA, 'all').length, 3);
  assert.deepEqual(reactorsFor(undefined, 'like'), []);
});

test('a tab that emptied out falls back to "All"', () => {
  const tabs = reactorTabs(DATA, ORDER);
  assert.equal(validTab(tabs, 'support'), 'support');
  assert.equal(validTab(tabs, 'celebrate'), 'all');
});
