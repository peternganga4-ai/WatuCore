import { Ban, Check, X } from 'lucide-react';
import Badge from '../../../components/common/Badge';
import Button from '../../../components/common/Button';
import { dateShort } from '../../../utils/format';
import { CORRECTION_KINDS } from '../../../utils/selfServiceRules';
import { CHANGE_TONES } from '../../../utils/changeFields';

const times = (inTime, outTime) => `${inTime || '—'} → ${outTime || '—'}`;

/** One correction request: what was asked, the outcome, and the allowed actions. */
export default function CorrectionRow({ row, isOwn, onDecide, onCancel }) {
  const approved = row.status === 'Approved';
  return (
    <li className="flex flex-wrap items-center gap-3 py-3">
      <div className="min-w-0 flex-1">
        <p className="text-[13px] font-medium text-ink">
          {isOwn ? '' : `${row.name} · `}{dateShort(row.date)} · {CORRECTION_KINDS[row.kind]?.label}
        </p>
        <p className="text-[11.5px] text-ink-muted">
          Requested {times(row.checkIn, row.checkOut)} · {row.reason}
        </p>
        {approved && (
          <p className="text-[11.5px] text-ink-muted">
            Was {times(row.original.checkIn, row.original.checkOut)}
            {row.original.status ? ` (${row.original.status})` : ''}
          </p>
        )}
        {row.reviewNote && <p className="text-[11.5px] text-ink-muted">Reviewer: {row.reviewNote}</p>}
      </div>
      <Badge tone={CHANGE_TONES[row.status] || 'neutral'} dot>{row.status}</Badge>
      {row.canReview && (
        <>
          <Button size="sm" variant="success" icon={Check} onClick={() => onDecide(row, 'approve')}>
            Approve
          </Button>
          <Button size="sm" variant="outline" icon={X} onClick={() => onDecide(row, 'reject')}>
            Reject
          </Button>
        </>
      )}
      {isOwn && row.status === 'Pending' && (
        <Button size="sm" variant="ghost" icon={Ban} onClick={() => onCancel(row)}>Cancel</Button>
      )}
    </li>
  );
}
