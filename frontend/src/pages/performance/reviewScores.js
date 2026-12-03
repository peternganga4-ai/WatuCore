// Review scores are out of 5; a review that has not been scored yet has score null.

export const isScored = (review) => typeof review?.score === 'number';

/** Average of scored reviews only (one decimal), or '—' when none are scored. */
export function averageScore(reviews = []) {
  const scored = reviews.filter(isScored);
  if (!scored.length) return '—';
  return (scored.reduce((sum, review) => sum + review.score, 0) / scored.length).toFixed(1);
}

/** "4.5/5", or "Not rated" for a review still awaiting its score. */
export const scoreLabel = (score) => (typeof score === 'number' ? `${score}/5` : 'Not rated');
