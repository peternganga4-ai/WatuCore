import { Check, X } from 'lucide-react';
import Button from '../../../components/common/Button';
import Avatar from '../../../components/common/Avatar';
import Modal from '../../../components/common/Modal';
import { Textarea } from '../../../components/common/Input';
import { dateLong } from '../../../utils/format';

const Term = ({ label, className, children }) => (
  <div className={className}>
    <dt className="text-ink-muted">{label}</dt>
    <dd className="font-medium text-ink">{children}</dd>
  </div>
);

/** Confirms an approval or rejection, with an optional note to the employee. */
export default function DecisionModal({ decider }) {
  const { decision, setDecision } = decider;
  const approving = decision?.action === 'approve';
  const request = decision?.request;
  return (
    <Modal
      open={!!decision}
      onClose={() => setDecision(null)}
      title={approving ? 'Approve leave request' : 'Reject leave request'}
      subtitle={decision ? `${request.name} · ${request.type} leave` : ''}
      footer={
        <>
          <Button variant="outline" onClick={() => setDecision(null)}>Cancel</Button>
          <Button variant={approving ? 'success' : 'danger'} icon={approving ? Check : X}
            loading={decider.pending} onClick={decider.submitDecision}>
            {approving ? 'Approve' : 'Reject'}
          </Button>
        </>
      }
    >
      {decision && (
        <div className="space-y-4">
          <div className="rounded-xl border border-[#ECE9F6] p-4">
            <div className="flex items-center gap-3">
              <Avatar name={request.name} />
              <div>
                <p className="text-[13.5px] font-semibold text-ink">{request.name}</p>
                <p className="text-[11.5px] text-ink-muted">{request.employeeId} · {request.department}</p>
              </div>
            </div>
            <dl className="mt-3 grid grid-cols-2 gap-2 text-[12px]">
              <Term label="Type">{request.type}</Term>
              <Term label="Days">{request.days}</Term>
              <Term label="Period" className="col-span-2">
                {dateLong(request.start)} → {dateLong(request.end)}
              </Term>
            </dl>
            <p className="mt-3 border-t border-[#F0EDF8] pt-2.5 text-[12.5px] leading-relaxed text-ink-muted">
              {request.reason}
            </p>
          </div>
          <Textarea
            label={approving ? 'Note to employee (optional)' : 'Reason for rejection'}
            rows={3}
            placeholder={approving ? 'Enjoy the break!' : 'Explain the decision so it can be discussed.'}
            value={decider.comment}
            onChange={(e) => decider.setComment(e.target.value)}
          />
        </div>
      )}
    </Modal>
  );
}
