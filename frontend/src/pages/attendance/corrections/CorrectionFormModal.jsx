import { Send } from 'lucide-react';
import Modal from '../../../components/common/Modal';
import Button from '../../../components/common/Button';
import { Input, Select, Textarea } from '../../../components/common/Input';
import { CORRECTION_KINDS } from '../../../utils/selfServiceRules';
import { todayIso } from '../../announcements/announcementForm';

const KIND_OPTIONS = Object.entries(CORRECTION_KINDS).map(([value, k]) => ({ value, label: k.label }));

/** Employee form for reporting an attendance problem on one day. */
export default function CorrectionFormModal({ request }) {
  const { form, errors, set } = request;
  return (
    <Modal open={!!form} onClose={request.close} title="Request an attendance correction"
      subtitle="Your manager or HR reviews it. The original record is kept."
      footer={
        <>
          <Button variant="outline" onClick={request.close}>Cancel</Button>
          <Button icon={Send} loading={request.pending} disabled={request.pending}
            onClick={request.submit}>
            Send request
          </Button>
        </>
      }>
      {form && (
        <div className="grid gap-4 sm:grid-cols-2">
          <Input label="Day" type="date" required max={todayIso()} value={form.date}
            error={errors.date} onChange={set('date')} />
          <Select label="What went wrong" required value={form.kind} placeholder="Choose one"
            options={KIND_OPTIONS} error={errors.kind} onChange={set('kind')} />
          <Input label="Correct clock-in" type="time" value={form.checkIn}
            error={errors.checkIn} onChange={set('checkIn')} />
          <Input label="Correct clock-out" type="time" value={form.checkOut}
            error={errors.checkOut} onChange={set('checkOut')} />
          <div className="sm:col-span-2">
            <Textarea label="Reason" required rows={3} maxLength={1000} value={form.reason}
              error={errors.reason} onChange={set('reason')} />
          </div>
        </div>
      )}
    </Modal>
  );
}
