import Badge from '../../../components/common/Badge';
import cn from '../../../utils/cn';

// Display bands only: >= 95% healthy, >= 88% watch, below that a concern.
const tone = (rate) => (rate >= 95 ? 'success' : rate >= 88 ? 'warning' : 'danger');
const bar = (rate) => (rate >= 95 ? 'bg-success' : rate >= 88 ? 'bg-warning' : 'bg-danger');

/** Attendance rate per department (server-calculated). */
export default function DepartmentRates({ departments }) {
  return (
    <div className="grid gap-4 p-5 sm:grid-cols-2 xl:grid-cols-3">
      {departments.map((d) => (
        <div key={d.name} className="rounded-xl border border-[#ECE9F6] p-4">
          <div className="flex items-baseline justify-between">
            <p className="text-[13px] font-semibold text-ink">{d.name}</p>
            <Badge tone={tone(d.rate)}>{d.rate}%</Badge>
          </div>
          <p className="mt-1 text-[11.5px] text-ink-muted">
            {d.present} present · {d.absent} absent · {d.late} late
          </p>
          <div className="mt-3 h-1.5 overflow-hidden rounded-full bg-[#F1EFF8]">
            <div className={cn('h-full rounded-full', bar(d.rate))} style={{ width: `${d.rate}%` }} />
          </div>
        </div>
      ))}
    </div>
  );
}
