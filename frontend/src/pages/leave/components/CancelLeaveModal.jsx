import { Ban } from 'lucide-react';
import Button from '../../../components/common/Button';
import Modal from '../../../components/common/Modal';
import { dateLong } from '../../../utils/format';

/** Confirms cancelling the signed-in employee's own leave request. */
export default function CancelLeaveModal({ canceller }) {
  const { cancelling, setCancelling } = canceller;
  return (
    <Modal
      open={!!cancelling}
      onClose={() => setCancelling(null)}
      title="Cancel leave request"
      subtitle={cancelling ? `${cancelling.type} leave · ${cancelling.days} days` : ''}
      footer={
        <>
          <Button variant="outline" onClick={() => setCancelling(null)}>Keep request</Button>
          <Button variant="danger" icon={Ban} loading={canceller.pending}
            onClick={canceller.confirmCancel}>
            Cancel request
          </Button>
        </>
      }
    >
      {cancelling && (
        <p className="text-[13px] leading-relaxed text-ink-muted">
          Your request for {dateLong(cancelling.start)} → {dateLong(cancelling.end)} will be
          marked Cancelled and its days returned to your balance. Your approver is notified.
          This cannot be undone; you can apply again if needed.
        </p>
      )}
    </Modal>
  );
}
