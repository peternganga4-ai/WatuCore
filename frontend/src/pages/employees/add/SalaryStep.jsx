import { Input, Select, Textarea, FieldGroup } from '../../../components/common/Input';
import { currency } from '../../../utils/format';
import SectionTitle from './SectionTitle';

const FREQUENCIES = ['Monthly', 'Bi-weekly', 'Weekly'];

/**
 * Step 3: gross pay only. The gross shown is basic + allowances for display;
 * statutory deductions are computed by the payroll engine on the server.
 */
export default function SalaryStep({ register, errors, values }) {
  const gross = currency(Number(values.basicSalary || 0) + Number(values.allowances || 0));
  return (
    <div>
      <SectionTitle
        title="Salary & benefits"
        subtitle="Figures are monthly KES unless you choose otherwise."
      />
      <FieldGroup>
        <Input label="Basic salary (KES)" type="number" min="0" step="1000" placeholder="195000" required
          error={errors.basicSalary?.message} {...register('basicSalary')} />
        <Input label="Allowances (KES)" type="number" min="0" step="500" placeholder="30000"
          error={errors.allowances?.message} {...register('allowances')} />
        <Select label="Salary frequency" required options={FREQUENCIES}
          error={errors.salaryFrequency?.message} {...register('salaryFrequency')} />
        <Input label="Gross (calculated)" readOnly value={gross} className="bg-[#FBFAFE] font-semibold" />
      </FieldGroup>
      <div className="mt-4">
        <Textarea label="Benefits" rows={3} placeholder="Medical (AAR Bronze), Pension 8%, Learning budget"
          {...register('benefits')} />
      </div>
      <div className="mt-4 rounded-xl border border-warning/25 bg-warning/[0.06] px-4 py-3">
        <p className="text-[12px] font-semibold text-[#B45309]">
          Statutory deductions are calculated by the payroll engine
        </p>
        <p className="mt-1 text-[12px] leading-relaxed text-ink-muted">
          PAYE, NSSF, SHA and the Affordable Housing Levy depend on current KRA and statutory schedules.
          They will be computed on the backend for each payroll run — this form only captures gross pay.
        </p>
      </div>
    </div>
  );
}
