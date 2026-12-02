import { PlayCircle } from 'lucide-react';
import Button from '../../../components/common/Button';
import Modal from '../../../components/common/Modal';
import { Input } from '../../../components/common/Input';

/** Confirms a new payroll run; the run still needs a second approver before payment. */
export default function RunPayrollModal({ runner, employeeCount }) {
  const { runOpen, setRunOpen, runForm, setRunForm } = runner;
  return (
    <Modal
      open={runOpen}
      onClose={() => setRunOpen(false)}
      title="Process payroll"
      subtitle="Runs once statutory schedules are confirmed for the period"
      footer={
        <>
          <Button variant="outline" onClick={() => setRunOpen(false)}>Cancel</Button>
          <Button icon={PlayCircle} loading={runner.pending} onClick={runner.submitRun}>Start run</Button>
        </>
      }
    >
      <div className="space-y-4">
        <Input label="Pay period" value={runForm.period} readOnly className="bg-[#FBFAFE]" />
        <Input
          label="Pay date"
          type="date"
          value={runForm.payDate}
          onChange={(e) => setRunForm({ ...runForm, payDate: e.target.value })}
        />
        <div className="rounded-xl border border-[#ECE9F6] bg-[#FBFAFE] p-4">
          <p className="text-[11px] font-semibold uppercase tracking-wide text-ink-muted">
            What this run will include
          </p>
          <ul className="mt-2 space-y-1.5 text-[12.5px] text-ink-muted">
            <li>• {employeeCount} employees on the payroll register</li>
            <li>• Attendance and unpaid-leave adjustments for the period</li>
            <li>• Statutory deductions recalculated by the payroll engine</li>
            <li>• Payslip generation for every employee</li>
          </ul>
        </div>
        <label
          className={'flex items-start gap-2.5 rounded-xl border border-warning/30 bg-warning/[0.06] p-3.5 '
            + 'text-[12.5px] leading-relaxed text-[#8A5A05] cursor-pointer'}
        >
          <input
            type="checkbox"
            checked={runForm.confirm}
            onChange={(e) => setRunForm({ ...runForm, confirm: e.target.checked })}
            className="mt-0.5 h-4 w-4 shrink-0 accent-brand"
          />
          I understand this creates a payroll run that must be reviewed and approved
          before any bank payment is released.
        </label>
      </div>
    </Modal>
  );
}
