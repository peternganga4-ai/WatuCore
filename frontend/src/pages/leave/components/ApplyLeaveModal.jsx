import { Send, Info } from 'lucide-react';
import Button from '../../../components/common/Button';
import Modal from '../../../components/common/Modal';
import { Input, Select, Textarea } from '../../../components/common/Input';
import { daysBetween } from '../leaveDates';

/** Leave application form; the API validates balance, overlap and notice. */
export default function ApplyLeaveModal({ apply, types }) {
  const { form, setForm } = apply;
  const field = (key) => (e) => setForm({ ...form, [key]: e.target.value });
  return (
    <Modal
      open={apply.applyOpen}
      onClose={() => apply.setApplyOpen(false)}
      title="Apply for leave"
      subtitle="Your manager and HR are notified as soon as you submit"
      footer={
        <>
          <Button variant="outline" onClick={() => apply.setApplyOpen(false)}>Cancel</Button>
          <Button icon={Send} loading={apply.pending} onClick={apply.submitApply}>Submit request</Button>
        </>
      }
    >
      <div className="space-y-4">
        <Select
          label="Leave type"
          required
          placeholder="Select leave type"
          options={types.map((t) => t.name)}
          value={form.type}
          onChange={field('type')}
        />
        <div className="grid grid-cols-2 gap-3">
          <Input label="Start date" type="date" required value={form.start} onChange={field('start')} />
          <Input label="End date" type="date" required value={form.end} onChange={field('end')} />
        </div>
        <div className="flex items-center justify-between rounded-xl bg-brand-pale px-4 py-3">
          <span className="text-[12.5px] font-medium text-brand-deep">Total working days requested</span>
          <span className="text-[16px] font-bold text-brand-deep">{daysBetween(form.start, form.end)}</span>
        </div>
        <Textarea
          label="Reason"
          rows={3}
          placeholder="Give your manager the context they need to decide quickly."
          value={form.reason}
          onChange={field('reason')}
        />
        <Input
          label="Handover notes (optional)"
          placeholder="Who covers your work while you are away?"
          value={form.handover}
          onChange={field('handover')}
        />
        <p className="flex items-start gap-1.5 text-[11.5px] leading-relaxed text-ink-muted">
          <Info size={13} className="mt-0.5 shrink-0" />
          Requests are checked against your remaining balance and the notice period for that leave type.
        </p>
      </div>
    </Modal>
  );
}
