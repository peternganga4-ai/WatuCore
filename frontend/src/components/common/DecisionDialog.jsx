import { Check, X } from 'lucide-react';
import Button from './Button';
import Modal from './Modal';
import { Textarea } from './Input';

/**
 * Approve / reject confirmation with optional feedback, for any reviewable item.
 * `decision` comes from useDecision: { target, action, note, setNote, close, submit, pending }.
 */
export default function DecisionDialog({ decision, title, summary }) {
  const approving = decision.action === 'approve';
  return (
    <Modal open={!!decision.target} onClose={decision.close}
      title={`${approving ? 'Approve' : 'Reject'} ${title}`} subtitle={summary}
      footer={
        <>
          <Button variant="outline" onClick={decision.close}>Cancel</Button>
          <Button variant={approving ? 'success' : 'danger'} icon={approving ? Check : X}
            loading={decision.pending} disabled={decision.pending} onClick={decision.submit}>
            {approving ? 'Approve' : 'Reject'}
          </Button>
        </>
      }>
      <Textarea label={approving ? 'Note (optional)' : 'Feedback for the employee'} rows={3}
        maxLength={500} value={decision.note} onChange={(e) => decision.setNote(e.target.value)}
        placeholder={approving ? '' : 'Explain what needs to change.'} />
    </Modal>
  );
}
