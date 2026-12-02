import { Send } from 'lucide-react';
import Button from '../../../components/common/Button';
import Modal from '../../../components/common/Modal';

/** Publishing notifies people and cannot be undone, so it is always confirmed. */
export default function PublishConfirm({ manager, audienceText }) {
  const { confirming, setConfirming, pending, confirmPublish } = manager;
  return (
    <Modal
      open={!!confirming}
      onClose={() => setConfirming(null)}
      title="Publish announcement?"
      subtitle={audienceText}
      footer={
        <>
          <Button variant="outline" onClick={() => setConfirming(null)}>Not yet</Button>
          <Button icon={Send} loading={pending} onClick={confirmPublish}>Publish and notify</Button>
        </>
      }
    >
      <p className="text-[13px] leading-relaxed text-ink-muted">
        Everyone in this audience will see it straight away and receive one notification.
        You can still edit or delete it later, but notifications cannot be recalled.
      </p>
    </Modal>
  );
}
