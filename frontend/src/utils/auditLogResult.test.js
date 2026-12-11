// Run from frontend/: node --test 'src/**/*.test.js'  (Node's built-in runner, no packages)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  auditListView, createLatestGate, failed, loaded, LOADING, readAuditPage,
} from './auditLogResult.js';

const ROW = { id: 7, actor: 'Jane', role: 'hr_manager', action: 'leave.applied', resource: 'leave',
  resourceId: '3', summary: 'Applied', ip: '10.0.0.1', status: 'success', time: '2026-12-01T08:00:00Z' };
const PAGE = { items: [ROW], pagination: { page: 2, perPage: 25, total: 26, pages: 2 } };

test('a slow earlier reply cannot replace a newer one', async () => {
  const gate = createLatestGate();
  const shown = [];
  const request = (value, ms) => {
    const ticket = gate.next();
    return new Promise((done) => setTimeout(done, ms, value))
      .then((reply) => { if (gate.isCurrent(ticket)) shown.push(reply); });
  };
  await Promise.all([request('old search', 30), request('new search', 5)]);
  assert.deepEqual(shown, ['new search']);
});

test('leaving the page makes any reply still in flight stale', () => {
  const gate = createLatestGate();
  const ticket = gate.next();
  gate.next(); // unmount
  assert.equal(gate.isCurrent(ticket), false);
});

test('the page keeps items exactly as served and reads the API pagination', () => {
  const page = readAuditPage(PAGE);
  assert.equal(page.items, PAGE.items);
  assert.deepEqual(page.items[0], ROW);
  assert.deepEqual(page.pagination, { page: 2, perPage: 25, total: 26, pages: 2 });
});

test('missing or broken pagination falls back to safe numbers', () => {
  assert.deepEqual(readAuditPage({ items: [ROW] }).pagination,
    { page: 1, perPage: 1, total: 1, pages: 1 });
  const odd = readAuditPage({ items: [], pagination: { page: -1, perPage: 0, total: 'x' } });
  assert.deepEqual(odd.pagination, { page: 1, perPage: 1, total: 0, pages: 1 });
});

test('a reply without an items list is an error, not an empty log', () => {
  for (const data of [null, {}, { items: 'x' }, []]) assert.throws(() => readAuditPage(data), TypeError);
});

test('loading and failure never carry rows from an earlier query', () => {
  assert.deepEqual([LOADING.items, LOADING.pagination], [[], null]);
  const error = failed({ status: 403, message: 'Your role does not allow this action.' });
  assert.deepEqual(error, { status: 'error', items: [], pagination: null,
    error: 'Your role does not allow this action.' });
  assert.equal(failed(undefined).error, 'The audit log could not be loaded.');
  assert.equal(loaded(PAGE).status, 'ready');
});

test('the screen state tells an empty log from a search with no matches', () => {
  const none = loaded({ items: [], pagination: { page: 1, perPage: 25, total: 0, pages: 1 } });
  const query = { page: 1, q: '', action: '' };
  assert.equal(auditListView(LOADING, query), 'loading');
  assert.equal(auditListView(failed(), query), 'error');
  assert.equal(auditListView(none, query), 'empty');
  assert.equal(auditListView(none, { ...query, q: 'Jane' }), 'no-match');
  assert.equal(auditListView(none, { ...query, action: 'leave.' }), 'no-match');
  assert.equal(auditListView(none, { ...query, page: 3 }), 'no-match'); // clearing returns to page 1
  assert.equal(auditListView(loaded(PAGE), query), 'ready');
});
