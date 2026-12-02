import { UserMinus } from 'lucide-react';
import Button from '../../../components/common/Button';
import Modal from '../../../components/common/Modal';

const CONSEQUENCES = 'mt-4 space-y-2 rounded-xl bg-[#FBFAFE] p-4 text-[12.5px] text-ink-muted '
  + 'ring-1 ring-inset ring-[#ECE9F6]';

/** Confirms deactivation; the API re-checks permission and records it in the audit log. */
export default function DeactivateModal({ target, onClose, onConfirm }) {
  return (
    <Modal
      open={!!target}
      onClose={onClose}
      title="Deactivate employee"
      subtitle={target ? `${target.name} · ${target.employeeId}` : ''}
      footer={
        <>
          <Button variant="outline" onClick={onClose}>Cancel</Button>
          <Button variant="danger" icon={UserMinus} onClick={onConfirm}>Deactivate employee</Button>
        </>
      }
    >
      <p className="text-[13.5px] leading-relaxed text-ink-muted">
        Deactivating ends access to the workspace and removes this person from future payroll runs.
        Their historical attendance, leave and payslip records are kept for compliance and audit.
      </p>
      <ul className={CONSEQUENCES}>
        <li>• Login access is revoked immediately.</li>
        <li>• Line manager and department records stay linked.</li>
        <li>• Reactivation is possible from the profile page.</li>
      </ul>
      <p className="mt-4 text-[11.5px] text-ink-muted">
        In production this action must be authorised again by the Flask API and written to the audit log.
      </p>
    </Modal>
  );
}
