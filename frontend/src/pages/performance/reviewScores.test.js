import { test } from 'node:test';
import assert from 'node:assert/strict';
import { averageScore, isScored, scoreLabel } from './reviewScores.js';

test('unscored reviews are left out of the average instead of counting as zero', () => {
  const reviews = [{ score: 4 }, { score: 5 }, { score: null }, { score: null }];
  assert.equal(averageScore(reviews), '4.5');
});

test('no scored reviews gives a dash, not NaN or zero', () => {
  assert.equal(averageScore([{ score: null }]), '—');
  assert.equal(averageScore([]), '—');
});

test('labels show the score out of 5 or that it is not rated yet', () => {
  assert.equal(scoreLabel(3.8), '3.8/5');
  assert.equal(scoreLabel(0), '0/5');
  assert.equal(scoreLabel(null), 'Not rated');
  assert.equal(isScored({ score: 0 }), true);
  assert.equal(isScored({ score: undefined }), false);
});
