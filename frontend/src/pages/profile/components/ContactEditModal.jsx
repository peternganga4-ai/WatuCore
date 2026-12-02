import Modal from '../../../components/common/Modal';
import Button from '../../../components/common/Button';
import { Input } from '../../../components/common/Input';

const fieldError = (errors, key) => {
  const value = errors?.[key];
  return Array.isArray(value) ? value[0] : value;
};

/** Form for the contact fields an employee may change without HR. */
export default function ContactEditModal({ editor }) {
  const { form, errors, set } = editor;
  return (
    <Modal
      open={!!form}
      onClose={editor.close}
      title="Edit contact details"
      subtitle="Employment, pay and identity details can only be changed by HR."
      footer={
        <>
          <Button variant="outline" onClick={editor.close}>Cancel</Button>
          <Button loading={editor.pending} disabled={editor.pending} onClick={editor.submit}>
            Save changes
          </Button>
        </>
      }
    >
      {form && (
        <div className="grid gap-4 sm:grid-cols-2">
          <Input label="Phone" value={form.phone} onChange={set('phone')}
            error={fieldError(errors, 'phone')} maxLength={40} />
          <Input label="County" value={form.county} onChange={set('county')} maxLength={80} />
          <Input label="Personal email" type="email" value={form.personalEmail}
            onChange={set('personalEmail')} error={fieldError(errors, 'personalEmail')}
            containerClass="sm:col-span-2" maxLength={180} />
          <Input label="Residential address" value={form.address} onChange={set('address')}
            containerClass="sm:col-span-2" maxLength={200} />
          <Input label="Emergency contact name" value={form.emergencyName}
            onChange={set('emergencyName')} maxLength={120} />
          <Input label="Relationship" value={form.emergencyRelationship}
            onChange={set('emergencyRelationship')} maxLength={60} />
          <Input label="Emergency contact phone" value={form.emergencyPhone}
            onChange={set('emergencyPhone')} maxLength={40} />
        </div>
      )}
    </Modal>
  );
}
