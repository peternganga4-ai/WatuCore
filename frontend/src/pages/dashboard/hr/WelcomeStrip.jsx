import { Link } from 'react-router-dom';
import { ArrowRight, Sparkles } from 'lucide-react';
import Button from '../../../components/common/Button';

const STRIP = 'mb-5 flex flex-col gap-3 rounded-2xl border border-brand-light/40 bg-brand-pale/60 px-5 py-4 '
  + 'sm:flex-row sm:items-center sm:justify-between';

/** The violet "needs your attention" strip under the page header. */
export default function WelcomeStrip({ pendingLeave, unreadCount, pending, canReviewLeave }) {
  return (
    <div className={STRIP}>
      <div className="flex items-start gap-3">
        <span className="grid h-9 w-9 shrink-0 place-items-center rounded-xl bg-white text-brand shadow-sm">
          <Sparkles size={17} />
        </span>
        <div>
          <p className="text-[13.5px] font-semibold text-brand-deep">
            {canReviewLeave ? `${pendingLeave} leave requests and ` : ''}{unreadCount} unread notifications
            {' '}need your attention
          </p>
          <p className="mt-0.5 text-[12.5px] text-ink-muted">
            {pending} upcoming deadlines fall in the next two weeks — Upcoming deadlines are based on
            current workspace records.
          </p>
        </div>
      </div>
      {canReviewLeave && (
        <Button size="sm" variant="secondary" as={Link} to="/app/leave" iconRight={ArrowRight}>
          Review leave
        </Button>
      )}
    </div>
  );
}
