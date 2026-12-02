import { Input, Select, FieldGroup } from '../../../components/common/Input';
import SectionTitle from './SectionTitle';

const EMPLOYMENT_TYPES = ['Full-time', 'Part-time', 'Contract', 'Internship'];
const NOTE = 'mt-4 rounded-xl bg-[#FBFAFE] px-4 py-3 text-[12px] leading-relaxed text-ink-muted '
  + 'ring-1 ring-inset ring-[#ECE9F6]';

/** Step 2: role, department and start date. */
export default function EmploymentStep({ register, errors, departments, departmentsError }) {
  const departmentOptions = departments.map(
    (department) => ({ value: String(department.id), label: department.name }),
  );
  return (
    <div>
      <SectionTitle title="Employment details" subtitle="Where this person sits in the organisation." />
      <FieldGroup>
        <Input label="Employee ID" placeholder="STG-0251" required error={errors.employeeId?.message}
          {...register('employeeId')} />
        <Select label="Department" required placeholder="Select department" options={departmentOptions}
          error={errors.departmentId?.message || departmentsError} {...register('departmentId')} />
        <Input label="Position / job title" placeholder="Senior Frontend Engineer" required
          error={errors.position?.message} {...register('position')} />
        <Select label="Employment type" required options={EMPLOYMENT_TYPES}
          error={errors.employmentType?.message} {...register('employmentType')} />
        <Input label="Joining date" type="date" required error={errors.joiningDate?.message}
          {...register('joiningDate')} />
        <Input label="Reporting manager" placeholder="Kevin Ochieng" error={errors.manager?.message}
          {...register('manager')} />
        <Input label="Work location" placeholder="Nairobi HQ" required error={errors.location?.message}
          {...register('location')} />
      </FieldGroup>
      <p className={NOTE}>
        New employees start on <strong className="text-ink">probation</strong> by default. HR can convert
        them to active after the probation review.
      </p>
    </div>
  );
}
