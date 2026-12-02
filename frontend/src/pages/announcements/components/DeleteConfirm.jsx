import { Trash2 } from 'lucide-react';
import Button from '../../../components/common/Button';
import Modal from '../../../components/common/Modal';

/** Confirms deleting an announcement; it disappears for every recipient at once. */
export default function DeleteConfirm({ target, onCancel, onConfirm, pending }) {
  return (
    <Modal
      open={!!target}
      onClose={onCancel}
      title="Delete announcement?"
      subtitle={target?.title || ''}
      footer={
        <>
          <Button variant="outline" onClick={onCancel}>Keep it</Button>
          <Button variant="danger" icon={Trash2} loading={pending} onClick={onConfirm}>Delete</Button>
        </>
      }
    >
      <p className="text-[13px] leading-relaxed text-ink-muted">
        It will no longer be visible to anyone. Notifications already delivered stay in people&apos;s inboxes.
      </p>
    </Modal>
  );
}
