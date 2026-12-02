import Badge from '../../../components/common/Badge';
import Avatar from '../../../components/common/Avatar';
import { currency, dateShort } from '../../../utils/format';

const ROW = 'flex items-baseline justify-between gap-3 border-b border-dashed border-[#E6E2F3] pb-1.5';

/** Read-only summary of everything entered, shown before saving. */
export default function RegistrationSummary({ values }) {
  const rows = [
    ['Employee ID', values.employeeId],
    ['Work email', values.email],
    ['Phone', values.phone],
    ['Employment type', values.employmentType],
    ['Joining date', values.joiningDate ? dateShort(values.joiningDate) : '—'],
    ['Reporting manager', values.manager || 'Not set'],
    ['Work location', values.location],
    ['Gross salary', currency(Number(values.basicSalary || 0) + Number(values.allowances || 0))],
    ['Salary frequency', values.salaryFrequency],
    ['Emergency contact', `${values.emergencyName || '—'} (${values.emergencyRelationship || '—'})`],
  ];
  return (
    <div className="mt-6 rounded-2xl border border-[#ECE9F6] bg-[#FBFAFE] p-4">
      <div className="flex items-center justify-between gap-2">
        <h4 className="text-[13px] font-semibold text-ink">Registration summary</h4>
        <Badge tone="brand">Review before saving</Badge>
      </div>
      <div className="mt-4 flex items-center gap-3">
        <Avatar name={`${values.firstName} ${values.lastName}`} size="lg" />
        <div className="min-w-0">
          <p className="truncate text-[15px] font-bold text-ink">
            {values.firstName} {values.lastName || '—'}
          </p>
          <p className="truncate text-[12.5px] text-ink-muted">
            {values.position || 'Position not set'} · {values.department || 'Department not set'}
          </p>
        </div>
      </div>
      <dl className="mt-4 grid gap-x-6 gap-y-2.5 sm:grid-cols-2">
        {rows.map(([label, value]) => (
          <div key={label} className={ROW}>
            <dt className="text-[11.5px] text-ink-muted">{label}</dt>
            <dd className="truncate text-[12.5px] font-medium text-ink">{value || '—'}</dd>
          </div>
        ))}
      </dl>
    </div>
  );
}
