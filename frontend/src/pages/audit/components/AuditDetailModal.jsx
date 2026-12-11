import { FileSearch } from 'lucide-react';
import Modal from '../../../components/common/Modal';
import Button from '../../../components/common/Button';
import EmptyState from '../../../components/common/EmptyState';
import ErrorState from '../../../components/common/ErrorState';
import { Loader } from '../../../components/common/Spinner';
import { changesFor, detailBodyView, entryFields } from '../../../utils/auditDetailState';
import AuditDetailChanges from './AuditDetailChanges';

/** The seven approved fields of the entry, from the reply once loaded, else the list row. */
function EntryFields({ entry }) {
  return (
    <dl className="grid gap-x-6 gap-y-3 sm:grid-cols-2">
      {entryFields(entry).map(({ label, value }) => (
        <div key={label} className={label === 'Summary' ? 'sm:col-span-2' : undefined}>
          <dt className="text-[11px] font-semibold uppercase tracking-wide text-ink-muted">{label}</dt>
          <dd className="mt-0.5 break-words text-[13px] text-ink">{value}</dd>
        </div>
      ))}
    </dl>
  );
}

function DetailBody({ state, onRetry }) {
  const view = detailBodyView(state);
  if (view === 'loading') return <Loader label="Loading change details…" />;
  if (view === 'error') {
    return <ErrorState title="The entry could not be loaded" description={state.error} onRetry={onRetry} />;
  }
  if (view === 'no-details') {
    return (
      <EmptyState icon={FileSearch} title="No change details"
        description="No change details are recorded for this type of event." />
    );
  }
  return view === 'details' ? <AuditDetailChanges view={changesFor(state)} /> : null;
}

/** One audit entry; Escape, the backdrop and Close all call the hook's close. */
export default function AuditDetailModal({ detail }) {
  const { state, close, retry } = detail;
  const entry = state.entry || state.row;
  return (
    <Modal
      open={state.status !== 'closed'}
      onClose={close}
      title="Audit entry"
      subtitle={entry ? entry.summary || entry.action : ''}
      size="lg"
      footer={<Button variant="outline" type="button" onClick={close}>Close</Button>}
    >
      {entry && (
        <div className="space-y-5">
          <EntryFields entry={entry} />
          <div className="border-t border-[#F0EDF8] pt-4">
            <DetailBody state={state} onRetry={retry} />
          </div>
        </div>
      )}
    </Modal>
  );
}
