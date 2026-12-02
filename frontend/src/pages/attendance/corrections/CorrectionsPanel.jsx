import { PenLine } from 'lucide-react';
import Button from '../../../components/common/Button';
import Card from '../../../components/common/Card';
import DecisionDialog from '../../../components/common/DecisionDialog';
import EmptyState from '../../../components/common/EmptyState';
import ErrorState from '../../../components/common/ErrorState';
import { Loader } from '../../../components/common/Spinner';
import useAsync from '../../../hooks/useAsync';
import useDecision from '../../../hooks/useDecision';
import { selfService } from '../../../services/selfService';
import { useCorrectionForm } from './useCorrectionForm';
import CorrectionFormModal from './CorrectionFormModal';
import CorrectionRow from './CorrectionRow';

/**
 * Attendance corrections: the caller's own requests plus, for HR and department
 * managers, the requests they may review (the API decides both lists).
 */
export default function CorrectionsPanel({ user, toast }) {
  const list = useAsync(() => selfService.corrections(), []);
  const request = useCorrectionForm({ toast, onDone: list.reload });
  const decision = useDecision({ toast, noun: 'Correction', onDone: list.reload,
    decide: (row, action, note) => selfService.decideCorrection(row.id, action, note) });
  const cancel = async (row) => {
    try {
      await selfService.cancelCorrection(row.id);
      toast.success('Correction request cancelled.');
      await list.reload();
    } catch (err) {
      toast.error(err?.message || 'The request could not be cancelled.');
    }
  };
  const rows = list.loading || list.error ? [] : list.data;
  return (
    <Card className="mt-5" header={{ title: 'Attendance corrections',
      subtitle: 'Report a missed clock-in or clock-out, a wrong time or a disputed day',
      action: user?.employeeRef && (
        <Button size="sm" icon={PenLine} onClick={request.open}>Request correction</Button>
      ) }}>
      {list.loading && <Loader label="Loading corrections…" />}
      {list.error && <ErrorState description={list.error} onRetry={list.reload} />}
      {!list.loading && !list.error && !rows.length && (
        <EmptyState title="No correction requests" description="Requests and their outcomes appear here." />
      )}
      <ul className="divide-y divide-[#F0EDF8]">
        {rows.map((row) => (
          <CorrectionRow key={row.id} row={row} isOwn={row.employeeRef === user?.employeeRef}
            onDecide={decision.open} onCancel={cancel} />
        ))}
      </ul>
      <CorrectionFormModal request={request} />
      <DecisionDialog decision={decision} title="correction"
        summary={decision.target ? `${decision.target.name} · ${decision.target.date}` : ''} />
    </Card>
  );
}
