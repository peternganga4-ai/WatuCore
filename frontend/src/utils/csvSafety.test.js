// Run from frontend/: node --test 'src/**/*.test.js'  (Node's built-in runner, no packages)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { csvSafe } from './csvSafety.js';

test('formula triggers are neutralised with a leading apostrophe', () => {
  for (const value of ['=1+1', '+SUM(A1)', '-2+3', '@user', '＝1+1', '=HYPERLINK("http://x")']) {
    assert.equal(csvSafe(value), `'${value}`, value);
  }
});

test('triggers hidden behind whitespace or control characters are caught', () => {
  for (const value of ['  =cmd', '\t=x', '\r@SUM(A1)', '\n+1', '\u0000=x', ' =x', '﻿=x']) {
    assert.equal(csvSafe(value), `'${value}`, JSON.stringify(value));
  }
});

test('numbers and plain numeric text stay numeric, including negatives', () => {
  assert.equal(csvSafe(-1500), -1500);
  assert.equal(csvSafe(0), 0);
  for (const value of ['-1500', '1,250.50', '-1,250.50', '+42', '3.5']) {
    assert.equal(csvSafe(value), value, value);
  }
});

test('ordinary text and empty values are unchanged', () => {
  for (const value of ['Amina Wanjiru', 'Human Resources', '2026-11-25', '']) {
    assert.equal(csvSafe(value), value);
  }
  assert.equal(csvSafe(null), null);
  assert.equal(csvSafe(undefined), undefined);
});
