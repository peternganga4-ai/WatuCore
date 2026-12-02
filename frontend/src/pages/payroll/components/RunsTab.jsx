import { Download } from 'lucide-react';
import Button from '../../../components/common/Button';
import { StatusBadge } from '../../../components/common/Badge';
import { currency, dateShort } from '../../../utils/format';
import { exportToCsv } from '../../../utils/export';
import RunFigure from './RunFigure';

/** Payroll runs with their status and totals, each exportable as a register. */
export default function RunsTab({ runs, register, toast }) {
  const exportRun = (run) => {
    exportToCsv(`payroll-${run.id}`, register, [
      ['Employee', 'name'], ['Gross', 'gross'], ['Deductions', 'deductions'], ['Net', 'net'],
    ]);
    toast.success(`${run.period} register exported.`);
  };
  return (
    <div className="p-4">
      <div className="space-y-3">
        {runs.map((run) => (
          <div
            key={run.id}
            className="flex flex-col gap-3 rounded-xl border border-[#ECE9F6] p-4 sm:flex-row sm:items-center"
          >
            <div className="min-w-0 flex-1">
              <div className="flex flex-wrap items-center gap-2">
                <p className="text-[13.5px] font-semibold text-ink">{run.period}</p>
                <StatusBadge status={run.status} />
              </div>
              <p className="mt-0.5 text-[11.5px] text-ink-muted">
                {run.status === 'Paid' ? `Paid on ${dateShort(run.runDate)}` : 'Not yet paid'}
                {' · '}{run.employees} employees
              </p>
            </div>
            <div className="grid grid-cols-3 gap-4 sm:gap-6">
              <RunFigure label="Gross" value={currency(run.gross)} />
              <RunFigure label="Deductions" value={currency(run.deductions)} />
              <RunFigure label="Net" value={currency(run.net)} strong />
            </div>
            <Button size="sm" variant="outline" icon={Download} onClick={() => exportRun(run)}>
              Register
            </Button>
          </div>
        ))}
      </div>
    </div>
  );
}
