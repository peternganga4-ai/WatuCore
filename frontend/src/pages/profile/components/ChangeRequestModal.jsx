import { Send } from 'lucide-react';
import Modal from '../../../components/common/Modal';
import Button from '../../../components/common/Button';
import { Input, Select, Textarea } from '../../../components/common/Input';
import { fieldInputType, fieldLabel } from '../../../utils/changeFields';

/** Ask HR to change one HR-controlled detail. */
export default function ChangeRequestModal({ changes }) {
  const { form, errors, set } = changes;
  const options = (changes.data?.fields || []).map((f) => ({ value: f, label: fieldLabel(f) }));
  return (
    <Modal open={!!form} onClose={changes.close} title="Request a change from HR"
      subtitle="HR checks the new value before it is applied to your record."
      footer={
        <>
          <Button variant="outline" onClick={changes.close}>Cancel</Button>
          <Button icon={Send} loading={changes.pending} disabled={changes.pending}
            onClick={changes.submit}>
            Send to HR
          </Button>
        </>
      }>
      {form && (
        <div className="space-y-4">
          <Select label="Detail" required value={form.field} placeholder="Choose a detail"
            options={options} error={errors.field} onChange={set('field')} />
          <Input label="Correct value" required type={fieldInputType(form.field)}
            value={form.value} error={errors.value} maxLength={120} onChange={set('value')} />
          <Textarea label="Reason (optional)" rows={3} maxLength={500} value={form.reason}
            onChange={set('reason')} />
        </div>
      )}
    </Modal>
  );
}
