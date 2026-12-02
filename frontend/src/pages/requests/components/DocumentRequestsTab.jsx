import { useState } from 'react';
import { Ban, Check, Send, X } from 'lucide-react';
import Badge from '../../../components/common/Badge';
import Button from '../../../components/common/Button';
import DecisionDialog from '../../../components/common/DecisionDialog';
import EmptyState from '../../../components/common/EmptyState';
import ErrorState from '../../../components/common/ErrorState';
import { Switch } from '../../../components/common/Input';
import { Loader } from '../../../components/common/Spinner';
import useAsync from '../../../hooks/useAsync';
import useDecision from '../../../hooks/useDecision';
import { documentService } from '../../../services/documents';
import { dateShort } from '../../../utils/format';
import { REQUEST_TONES } from '../../documents/documentDisplay';
import { useRequestDocument } from '../useRequestDocument';
import RequestDocumentModal from './RequestDocumentModal';

/**
 * Every document request in the tenant. "Missing only" shows requests still
 * awaiting a document; submitted ones can be reviewed from here.
 */
export default function DocumentRequestsTab({ directory, toast }) {
  const [openOnly, setOpenOnly] = useState(true);
  const list = useAsync(() => documentService.requests(openOnly ? { open: 1 } : {}), [openOnly]);
  const requester = useRequestDocument({ toast, onDone: list.reload });
  const decision = useDecision({ toast, noun: 'Document', onDone: list.reload,
    decide: (row, action, note) => documentService.review(row.documentId, action, note) });
  const cancel = async (row) => {
    try {
      await documentService.cancelRequest(row.id);
      toast.success('Request cancelled.');
      await list.reload();
    } catch (err) {
      toast.error(err?.message || 'The request could not be cancelled.');
    }
  };
  const name = (row) => directory.names[row.employeeRef] || `Employee #${row.employeeRef}`;
  return (
    <div>
      <div className="mb-4 flex flex-wrap items-center gap-3">
        <Switch checked={openOnly} onChange={setOpenOnly} label="Missing or awaiting review only" />
        <Button className="ml-auto" icon={Send} onClick={() => requester.open()}>Request document</Button>
      </div>
      {list.loading && <Loader label="Loading requests…" />}
      {list.error && <ErrorState description={list.error} onRetry={list.reload} />}
      {!list.loading && !list.error && !list.data.length && (
        <EmptyState title="No document requests" description="Requests you send appear here." />
      )}
      <ul className="divide-y divide-[#F0EDF8]">
        {(list.loading || list.error ? [] : list.data).map((row) => (
          <li key={row.id} className="flex flex-wrap items-center gap-3 py-3">
            <div className="min-w-0 flex-1">
              <p className="text-[13px] font-medium text-ink">{name(row)} · {row.category}</p>
              <p className="text-[11px] text-ink-muted">
                {row.dueDate ? `Due ${dateShort(row.dueDate)}` : 'No due date'}
                {row.note ? ` · ${row.note}` : ''}
              </p>
            </div>
            {row.overdue && <Badge tone="danger">Overdue</Badge>}
            <Badge tone={REQUEST_TONES[row.status] || 'neutral'} dot>{row.status}</Badge>
            {row.status === 'Submitted' && row.documentId && (
              <>
                <Button size="sm" variant="success" icon={Check}
                  onClick={() => decision.open(row, 'approve')}>Approve</Button>
                <Button size="sm" variant="outline" icon={X}
                  onClick={() => decision.open(row, 'reject')}>Reject</Button>
              </>
            )}
            {['Requested', 'Submitted'].includes(row.status) && (
              <Button size="sm" variant="ghost" icon={Ban} onClick={() => cancel(row)}>Cancel</Button>
            )}
          </li>
        ))}
      </ul>
      <RequestDocumentModal requester={requester} employees={directory.employees}
        categories={directory.categories} />
      <DecisionDialog decision={decision} title="document"
        summary={decision.target ? `${name(decision.target)} · ${decision.target.category}` : ''} />
    </div>
  );
}
