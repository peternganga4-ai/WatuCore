import Card from '../../../components/common/Card';
import { currency, dateLong } from '../../../utils/format';
import PayTile from './PayTile';

/** Contract details and the salary structure (shown only when the API returns it). */
export default function EmploymentTab({ emp, gross }) {
  const details = [
    ['Employee ID', emp.employeeId],
    ['Employment type', emp.employmentType],
    ['Status', emp.status],
    ['Department', emp.department],
    ['Position', emp.position],
    ['Reporting manager', emp.manager || '—'],
    ['Work location', emp.location],
    ['Joining date', emp.joiningDate ? dateLong(emp.joiningDate) : '—'],
    ['Probation ends', emp.probationEnd ? dateLong(emp.probationEnd) : '—'],
    ['Contract', emp.contractType || 'Permanent'],
  ];
  return (
    <>
      <Card header={{ title: "Employment details", subtitle: "Contract and organisational information" }}>
        <dl className="grid gap-x-8 gap-y-4 sm:grid-cols-2">
          {details.map(([label, value]) => (
            <div key={label}>
              <dt className="text-[11px] uppercase tracking-wide text-ink-muted">{label}</dt>
              <dd className="mt-0.5 text-[13.5px] font-medium text-ink">{value}</dd>
            </div>
          ))}
        </dl>
      </Card>

      {gross != null && (
        <Card header={{ title: "Compensation", subtitle: "Illustrative structure captured at onboarding" }}>
          <div className="grid gap-3 sm:grid-cols-3">
            <PayTile label="Basic salary" value={currency(emp.basicSalary || 0)} />
            <PayTile label="Allowances" value={currency(emp.allowances || 0)} />
            <PayTile label="Gross" value={currency(gross)} highlight />
          </div>
          <p className="mt-4 text-[11.5px] leading-relaxed text-ink-muted">
            Statutory deductions (PAYE, NSSF, SHA, Housing Levy) are applied by the payroll engine at run time,
            not stored on the employee record. Payroll figures in this demo are illustrative only.
          </p>
        </Card>
      )}
    </>
  );
}
