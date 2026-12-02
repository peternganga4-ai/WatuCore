import { useState } from 'react';
import { Check, X } from 'lucide-react';
import Badge from '../../../components/common/Badge';
import Button from '../../../components/common/Button';
import DecisionDialog from '../../../components/common/DecisionDialog';
import EmptyState from '../../../components/common/EmptyState';
import ErrorState from '../../../components/common/ErrorState';
import Tabs from '../../../components/common/Tabs';
import { Loader } from '../../../components/common/Spinner';
import useAsync from '../../../hooks/useAsync';
import useDecision from '../../../hooks/useDecision';
import { selfService } from '../../../services/selfService';
import { CHANGE_TONES, fieldLabel } from '../../../utils/changeFields';
import { dateShort } from '../../../utils/format';

const FILTERS = ['Pending', 'Approved', 'Rejected'].map((s) => ({ value: s, label: s }));

/** Employee requests to change HR-controlled details. Approving applies the change. */
export default function ChangeRequestsTab({ directory, toast }) {
  const [status, setStatus] = useState('Pending');
  const list = useAsync(() => selfService.changeRequests({ status }), [status]);
  const decision = useDecision({ toast, noun: 'Change request', onDone: list.reload,
    decide: (row, action, note) => selfService.decideChange(row.id, action, note) });
  const name = (row) => directory.names[row.employeeRef] || `Employee #${row.employeeRef}`;
  const rows = list.loading || list.error ? [] : list.data;
  return (
    <div>
      <Tabs variant="pill" active={status} onChange={setStatus} tabs={FILTERS} className="mb-4" />
      {list.loading && <Loader label="Loading change requests…" />}
      {list.error && <ErrorState description={list.error} onRetry={list.reload} />}
      {!list.loading && !list.error && !rows.length && (
        <EmptyState title={`No ${status.toLowerCase()} change requests`} />
      )}
      <ul className="divide-y divide-[#F0EDF8]">
        {rows.map((row) => (
          <li key={row.id} className="flex flex-wrap items-center gap-3 py-3">
            <div className="min-w-0 flex-1">
              <p className="text-[13px] font-medium text-ink">
                {name(row)} · {fieldLabel(row.field)}
              </p>
              <p className="text-[11.5px] text-ink-muted">
                {row.currentValue || '—'} → <span className="font-semibold text-ink">
                  {row.requestedValue || '—'}</span>
                {' · '}{dateShort(row.requestedAt)}{row.reason ? ` · ${row.reason}` : ''}
              </p>
              {row.reviewNote && <p className="text-[11.5px] text-ink-muted">Note: {row.reviewNote}</p>}
            </div>
            <Badge tone={CHANGE_TONES[row.status] || 'neutral'} dot>{row.status}</Badge>
            {row.status === 'Pending' && (
              <>
                <Button size="sm" variant="success" icon={Check}
                  onClick={() => decision.open(row, 'approve')}>Approve</Button>
                <Button size="sm" variant="outline" icon={X}
                  onClick={() => decision.open(row, 'reject')}>Reject</Button>
              </>
            )}
          </li>
        ))}
      </ul>
      <DecisionDialog decision={decision} title="change request"
        summary={decision.target
          ? `${name(decision.target)} · ${fieldLabel(decision.target.field)}` : ''} />
    </div>
  );
}
