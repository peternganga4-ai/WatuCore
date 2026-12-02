import { Ban, FilePen } from 'lucide-react';
import Badge from '../../../components/common/Badge';
import Button from '../../../components/common/Button';
import Card from '../../../components/common/Card';
import ErrorState from '../../../components/common/ErrorState';
import { Loader } from '../../../components/common/Spinner';
import { CHANGE_TONES, fieldLabel } from '../../../utils/changeFields';
import { dateShort } from '../../../utils/format';

/** The employee's requests to change HR-controlled details, with their outcomes. */
export default function ChangeRequestsCard({ changes }) {
  const rows = changes.data?.requests || [];
  return (
    <Card header={{ title: 'Requests to HR',
      subtitle: 'Name, identity, statutory and bank details change only after HR approval',
      action: <Button size="sm" variant="outline" icon={FilePen} onClick={changes.open}>
        Request a change</Button> }}>
      {changes.loading && <Loader label="Loading requests…" />}
      {changes.error && <ErrorState description={changes.error} onRetry={changes.reload} />}
      {!changes.loading && !changes.error && !rows.length && (
        <p className="text-[13px] text-ink-muted">You have not requested any changes.</p>
      )}
      <ul className="divide-y divide-[#F0EDF8]">
        {rows.map((row) => (
          <li key={row.id} className="flex flex-wrap items-center gap-3 py-3">
            <div className="min-w-0 flex-1">
              <p className="text-[13px] font-medium text-ink">
                {fieldLabel(row.field)} → {row.requestedValue || '—'}
              </p>
              <p className="text-[11.5px] text-ink-muted">
                Requested {dateShort(row.requestedAt)}
                {row.reviewNote ? ` · HR: ${row.reviewNote}` : ''}
              </p>
            </div>
            <Badge tone={CHANGE_TONES[row.status] || 'neutral'} dot>{row.status}</Badge>
            {row.status === 'Pending' && (
              <Button size="sm" variant="ghost" icon={Ban} onClick={() => changes.cancel(row)}>
                Cancel
              </Button>
            )}
          </li>
        ))}
      </ul>
    </Card>
  );
}
