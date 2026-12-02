import { PenLine } from 'lucide-react';
import Button from '../../../components/common/Button';
import Modal from '../../../components/common/Modal';
import { Input } from '../../../components/common/Input';

const LABEL = 'mb-1.5 block text-[12.5px] font-semibold text-ink';

/** Manual attendance entry for HR roles; entries are flagged for manager review. */
export default function ManualEntryModal({ entry, directory }) {
  const { manual, setManual } = entry;
  const field = (key) => (e) => setManual({ ...manual, [key]: e.target.value });
  return (
    <Modal
      open={entry.manualOpen}
      onClose={() => entry.setManualOpen(false)}
      title="Manual attendance entry"
      subtitle="For forgotten check-ins, field staff and corrections"
      footer={
        <>
          <Button variant="outline" onClick={() => entry.setManualOpen(false)}>Cancel</Button>
          <Button icon={PenLine} loading={entry.pending} onClick={entry.submitManual}>Save entry</Button>
        </>
      }
    >
      <div className="space-y-4">
        <div>
          <label className={LABEL}>Employee</label>
          <select value={manual.employee} onChange={field('employee')} className="field">
            <option value="">Select an employee…</option>
            {(directory || []).map((e) => (
              <option key={e.id} value={e.id}>{e.name} · {e.employeeId}</option>
            ))}
          </select>
        </div>
        <Input label="Date" type="date" value={manual.date} onChange={field('date')} />
        <div className="grid grid-cols-2 gap-3">
          <Input label="Check in" type="time" value={manual.checkIn} onChange={field('checkIn')} />
          <Input label="Check out" type="time" value={manual.checkOut} onChange={field('checkOut')} />
        </div>
        <div>
          <label className={LABEL}>Reason (optional)</label>
          <textarea
            rows={2}
            value={manual.note}
            onChange={field('note')}
            placeholder="Client visit, biometric failure…"
            className="field resize-none"
          />
        </div>
        <p className="rounded-lg bg-warning/[0.07] px-3 py-2 text-[11.5px] leading-relaxed text-[#8A5A05]">
          Manual entries are flagged for manager review so payroll cannot be changed silently.
        </p>
      </div>
    </Modal>
  );
}
