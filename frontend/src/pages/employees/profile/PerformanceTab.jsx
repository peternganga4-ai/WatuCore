import { Award } from 'lucide-react';
import Card from '../../../components/common/Card';
import Badge from '../../../components/common/Badge';
import ProgressBar from '../../../components/common/ProgressBar';
import EmptyState from '../../../components/common/EmptyState';
import { isScored, scoreLabel } from '../../performance/reviewScores';

const scoreTone = (score) => (typeof score !== 'number' ? 'neutral'
  : score >= 4 ? 'success' : score >= 3 ? 'warning' : 'danger');

/** This employee's performance reviews (scores out of 5). */
export default function PerformanceTab({ reviews }) {
  return (
    <Card header={{ title: 'Performance reviews', subtitle: 'Ratings and goals' }}>
      {reviews.length ? (
        <div className="space-y-4">
          {reviews.map((r) => (
            <div key={r.id} className="rounded-xl border border-[#ECE9F6] p-4">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <p className="text-[13.5px] font-semibold text-ink">{r.cycle || 'Review cycle'}</p>
                  <p className="text-[11.5px] text-ink-muted">Reviewed by {r.reviewer || 'HR'}</p>
                </div>
                <Badge tone={scoreTone(r.score)}>{scoreLabel(r.score)}</Badge>
              </div>
              {isScored(r) && (
                <div className="mt-3">
                  <ProgressBar value={(r.score / 5) * 100} tone={r.score >= 4 ? 'success' : 'brand'} />
                </div>
              )}
              {r.feedback && (
                <p className="mt-3 text-[12.5px] leading-relaxed text-ink-muted">{r.feedback}</p>
              )}
            </div>
          ))}
        </div>
      ) : (
        <EmptyState icon={Award} title="No reviews yet"
          description="Reviews appear after the first performance cycle closes." />
      )}
    </Card>
  );
}
