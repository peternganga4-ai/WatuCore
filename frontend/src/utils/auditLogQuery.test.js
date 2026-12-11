// Run from frontend/: node --test 'src/**/*.test.js'  (Node's built-in runner, no packages)
import { test, mock } from 'node:test';
import assert from 'node:assert/strict';
import { auditLogsParams } from '../services/auditRequests.js';
import {
  ACTION_FILTERS, actionLabel, actionValue, auditLogsRequest, auditQueryReducer,
  createDebouncer, INITIAL_QUERY, PAGE_SIZE, SEARCH_DELAY_MS,
} from './auditLogQuery.js';

const on = (state, ...events) => events.reduce(auditQueryReducer, state);

test('a new search or area goes back to page 1', () => {
  const paged = on(INITIAL_QUERY, { type: 'page', page: 4 });
  assert.deepEqual(on(paged, { type: 'search', q: ' Jane ' }), { page: 1, q: 'Jane', action: '' });
  assert.deepEqual(on(paged, { type: 'action', action: 'leave.' }),
    { page: 1, q: '', action: 'leave.' });
});

test('an unchanged search, area or page keeps the same state, so nothing reloads', () => {
  const state = on(INITIAL_QUERY, { type: 'search', q: 'Jane' }, { type: 'page', page: 2 });
  assert.equal(on(state, { type: 'search', q: 'Jane  ' }), state);
  assert.equal(on(state, { type: 'page', page: 2 }), state);
  assert.equal(on(INITIAL_QUERY, { type: 'reset' }), INITIAL_QUERY);
  assert.equal(on(INITIAL_QUERY, { type: 'search', q: '   ' }), INITIAL_QUERY);
});

test('bad pages fall back to 1 and unknown areas to all areas', () => {
  for (const page of [0, -2, 1.5, '3', null]) {
    assert.equal(on({ ...INITIAL_QUERY, page: 5 }, { type: 'page', page }).page, 1);
  }
  assert.equal(on(INITIAL_QUERY, { type: 'action', action: 'salary.' }).action, '');
  const filtered = on(INITIAL_QUERY, { type: 'action', action: 'auth.' });
  assert.equal(on(filtered, { type: 'action', action: '%' }).action, '');
});

test('clearing restores the first page with no search or area', () => {
  const busy = on(INITIAL_QUERY, { type: 'search', q: 'x' }, { type: 'action', action: 'user.' },
    { type: 'page', page: 3 });
  assert.equal(on(busy, { type: 'reset' }), INITIAL_QUERY);
});

test('requests carry the page, the API default page size, search and area only', () => {
  assert.equal(PAGE_SIZE, 25);
  const query = { page: 3, q: 'Jane', action: 'attendance.' };
  assert.deepEqual(auditLogsParams(auditLogsRequest(query)),
    { page: 3, perPage: 25, q: 'Jane', action: 'attendance.' });
  assert.deepEqual(auditLogsParams(auditLogsRequest(INITIAL_QUERY)), { page: 1, perPage: 25 });
});

test('area filters are distinct dotted prefixes with labels both ways', () => {
  const values = ACTION_FILTERS.map((filter) => filter.value);
  assert.equal(new Set(values).size, values.length);
  assert.ok(values.every((value) => /^[a-z]+\.$/.test(value)));
  assert.equal(actionValue(actionLabel('payroll.')), 'payroll.');
  assert.deepEqual([actionLabel(''), actionValue('All')], ['', '']);
});

test('search waits for typing to pause and sends only the last value', () => {
  mock.timers.enable({ apis: ['setTimeout'] });
  try {
    const seen = [];
    const debouncer = createDebouncer((value) => seen.push(value));
    debouncer.call('J');
    mock.timers.tick(SEARCH_DELAY_MS - 1);
    debouncer.call('Ja');
    mock.timers.tick(SEARCH_DELAY_MS - 1);
    assert.deepEqual(seen, []);
    mock.timers.tick(1);
    assert.deepEqual(seen, ['Ja']);
    debouncer.call('Jan');
    debouncer.cancel();
    mock.timers.tick(SEARCH_DELAY_MS * 2);
    assert.deepEqual(seen, ['Ja']);
  } finally {
    mock.timers.reset();
  }
});
