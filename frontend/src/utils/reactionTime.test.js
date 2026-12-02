// Run from frontend/: node --test 'src/**/*.test.js'  (Node's built-in runner, no packages)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { exactReactionTime, relativeReactionTime, safeTimeZone } from './reactionTime.js';

const NOW = new Date('2026-11-28T12:00:00Z'); // 15:00 in Nairobi
const ago = (ms) => new Date(NOW.getTime() - ms).toISOString();
const MINUTE = 60 * 1000;

test('recent reactions read as minutes and hours ago', () => {
  assert.equal(relativeReactionTime(ago(20 * 1000), 'Africa/Nairobi', NOW), 'Just now');
  assert.equal(relativeReactionTime(ago(MINUTE), 'Africa/Nairobi', NOW), '1 minute ago');
  assert.equal(relativeReactionTime(ago(2 * MINUTE), 'Africa/Nairobi', NOW), '2 minutes ago');
  assert.equal(relativeReactionTime(ago(60 * MINUTE), 'Africa/Nairobi', NOW), '1 hour ago');
});

test('"Yesterday" follows the company calendar, not UTC', () => {
  // 21:30 UTC on the 27th is already 00:30 on the 28th in Nairobi: still "today" there.
  assert.equal(relativeReactionTime('2026-11-27T21:30:00Z', 'Africa/Nairobi', NOW),
    '14 hours ago');
  assert.equal(relativeReactionTime('2026-11-27T21:30:00Z', 'UTC', NOW), 'Yesterday');
  assert.equal(relativeReactionTime('2026-11-25T09:00:00Z', 'Africa/Nairobi', NOW), '3 days ago');
});

test('older reactions show a date, with the year only when it differs', () => {
  assert.equal(relativeReactionTime('2026-11-01T09:00:00Z', 'Africa/Nairobi', NOW), '1 Nov');
  assert.equal(relativeReactionTime('2025-03-04T09:00:00Z', 'Africa/Nairobi', NOW), '4 Mar 2025');
});

test('the exact time is converted from UTC into the company zone', () => {
  const exact = exactReactionTime('2026-11-28T11:05:00Z', 'Africa/Nairobi');
  assert.match(exact, /28 Nov 2026/);
  assert.match(exact, /14:05/);
  assert.match(exactReactionTime('2026-11-28T11:05:00Z', 'UTC'), /11:05/);
});

test('a missing or unknown zone falls back to Africa/Nairobi; bad input is blank', () => {
  assert.equal(safeTimeZone(undefined), 'Africa/Nairobi');
  assert.equal(safeTimeZone('Mars/Olympus'), 'Africa/Nairobi');
  assert.match(exactReactionTime('2026-11-28T11:05:00Z', 'Mars/Olympus'), /14:05/);
  assert.equal(relativeReactionTime('not a date', 'UTC', NOW), '');
  assert.equal(exactReactionTime(null, 'UTC'), '');
});
