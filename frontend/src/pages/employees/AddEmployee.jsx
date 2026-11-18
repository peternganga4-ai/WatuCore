import { useEffect, useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useForm, FormProvider } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import {
  ArrowLeft, ArrowRight, Check, User, Briefcase, Wallet, PhoneCall, CheckCircle2,
} from 'lucide-react';
import PageHeader from '../../components/layout/PageHeader';
import Card from '../../components/common/Card';
import Button from '../../components/common/Button';
import { Input, Select, Textarea, FieldGroup } from '../../components/common/Input';
import Badge from '../../components/common/Badge';
import Avatar from '../../components/common/Avatar';
import cn from '../../utils/cn';
import { employeeService } from '../../services/employees';
import { currency, dateShort } from '../../utils/format';
import { useUI } from '../../context/UIContext';

const stepFields = [
  ['firstName', 'lastName', 'email', 'phone', 'dob', 'gender', 'nationality', 'address'],
  ['employeeId', 'departmentId', 'position', 'employmentType', 'joiningDate', 'manager', 'location'],
  ['basicSalary', 'allowances', 'salaryFrequency'],
  ['emergencyName', 'emergencyRelationship', 'emergencyPhone'],
];

const baseSchema = {
  // Step 1 — personal
  firstName: z.string().min(2, 'First name is required'),
  lastName: z.string().min(2, 'Last name is required'),
  email: z.string().min(1, 'Email is required').email('Enter a valid email address'),
  phone: z
    .string()
    .min(9, 'Enter a valid phone number')
    .regex(/^[+\d][\d\s-()]{8,}$/, 'Use digits, spaces, + or - only'),
  dob: z.string().min(1, 'Date of birth is required'),
  gender: z.string().min(1, 'Select a gender'),
  nationality: z.string().min(2, 'Nationality is required'),
  address: z.string().min(5, 'Address is required'),
  county: z.string().optional(),

  // Step 2 — employment
  employeeId: z.string().min(3, 'Employee ID is required'),
  departmentId: z.string().min(1, 'Select a department'),
  position: z.string().min(2, 'Position is required'),
  employmentType: z.string().min(1, 'Select an employment type'),
  joiningDate: z.string().min(1, 'Joining date is required'),
  manager: z.string().optional(),
  location: z.string().min(2, 'Work location is required'),

  // Step 3 — salary
  basicSalary: z.coerce.number({ invalid_type_error: 'Enter the basic salary' }).min(1, 'Basic salary must be greater than zero'),
  allowances: z.coerce.number().min(0, 'Allowances cannot be negative').default(0),
  benefits: z.string().optional(),
  salaryFrequency: z.string().min(1, 'Select a salary frequency'),

  // Step 4 — emergency contact
  emergencyName: z.string().min(2, 'Contact name is required'),
  emergencyRelationship: z.string().min(2, 'Relationship is required'),
  emergencyPhone: z
    .string()
    .min(9, 'Enter a valid phone number')
    .regex(/^[+\d][\d\s-()]{8,}$/, 'Use digits, spaces, + or - only'),
};

const stepSchemas = [
  z.object(Object.fromEntries(stepFields[0].map((k) => [k, baseSchema[k]]))),
  z.object(Object.fromEntries(stepFields[1].map((k) => [k, baseSchema[k]]))),
  z.object(Object.fromEntries(stepFields[2].map((k) => [k, baseSchema[k]]))),
  z.object(Object.fromEntries(stepFields[3].map((k) => [k, baseSchema[k]]))),
];

const fullSchema = z.object(baseSchema);

const steps = [
  { id: 1, title: 'Personal information', hint: 'Identity and contact details', icon: User },
  { id: 2, title: 'Employment details', hint: 'Role, department and start date', icon: Briefcase },
  { id: 3, title: 'Salary & benefits', hint: 'Pay structure and benefits', icon: Wallet },
  { id: 4, title: 'Emergency contact', hint: 'Who we call if something happens', icon: PhoneCall },
];

export default function AddEmployee() {
  const navigate = useNavigate();
  const { toast } = useUI();
  const [step, setStep] = useState(0);
  const [submitting, setSubmitting] = useState(false);
  const [departments, setDepartments] = useState([]);
  const [departmentsError, setDepartmentsError] = useState('');
  useEffect(() => {
    let active = true;
    employeeService.departments()
      .then((rows) => { if (active) { setDepartments(rows); setDepartmentsError(''); } })
      .catch((err) => { if (active) setDepartmentsError(err?.message || 'Could not load departments.'); });
    return () => { active = false; };
  }, []);

  const methods = useForm({
    resolver: zodResolver(fullSchema),
    mode: 'onTouched',
    defaultValues: {
      firstName: '', lastName: '', email: '', phone: '', dob: '', gender: '', nationality: 'Kenyan',
      address: '', county: '', employeeId: '', departmentId: '', position: '', employmentType: 'Full-time',
      joiningDate: '', manager: '', location: 'Nairobi HQ', basicSalary: '', allowances: 0,
      benefits: '', salaryFrequency: 'Monthly', emergencyName: '', emergencyRelationship: '', emergencyPhone: '',
    },
  });

  const { register, handleSubmit, trigger, watch, formState } = methods;
  const values = watch();

  const next = async () => {
    const fields = stepFields[step];
    const schema = stepSchemas[step];
    const ok = await trigger(fields);
    if (!ok) return;
    // validate the step in isolation so a future-step error cannot block progress
    const slice = Object.fromEntries(fields.map((f) => [f, values[f]]));
    const parsed = schema.safeParse(slice);
    if (!parsed.success) {
      const issues = parsed.error.issues;
      issues.forEach((issue) => {
        methods.setError(issue.path[0], { type: 'manual', message: issue.message });
      });
      return;
    }
    setStep((s) => Math.min(steps.length - 1, s + 1));
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const back = () => {
    setStep((s) => Math.max(0, s - 1));
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const onSubmit = async (data) => {
    setSubmitting(true);
    try {
      const { departmentId, ...employee } = data;
      const departmentName = departments.find((department) => String(department.id) === departmentId)?.name;
      await employeeService.create({ ...employee, departmentId: Number(departmentId), status: 'Probation' });
      toast.success(data.firstName + ' ' + data.lastName + ' was added to ' + (departmentName || 'the department') + '.', 'Employee onboarded');
      navigate('/app/employees');
    } catch (err) {
      toast.error(err?.message || 'Could not save the employee record.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div>
      <PageHeader
        title="Add employee"
        description="Create a complete employee record in four short steps. Nothing is saved until you confirm the summary."
        actions={<Button variant="outline" icon={ArrowLeft} as={Link} to="/app/employees">Back to directory</Button>}
      />

      <div className="grid gap-5 lg:grid-cols-[260px_1fr]">
        {/* Stepper */}
        <aside className="card h-fit p-4 lg:sticky lg:top-24">
          <ol className="space-y-1">
            {steps.map((s, i) => {
              const done = i < step;
              const current = i === step;
              return (
                <li key={s.id}>
                  <button
                    type="button"
                    onClick={() => i < step && setStep(i)}
                    className={cn(
                      'flex w-full items-start gap-3 rounded-xl px-3 py-2.5 text-left transition',
                      current && 'bg-brand-pale',
                      i < step && 'hover:bg-[#FBFAFE]'
                    )}
                  >
                    <span
                      className={cn(
                        'mt-0.5 grid h-6 w-6 shrink-0 place-items-center rounded-full text-[11px] font-bold',
                        done && 'bg-success text-white',
                        current && 'bg-brand text-white',
                        !done && !current && 'bg-[#F1EFF8] text-ink-muted'
                      )}
                    >
                      {done ? <Check size={13} strokeWidth={3} /> : s.id}
                    </span>
                    <span className="min-w-0">
                      <span className={cn('block text-[12.5px] font-semibold', current ? 'text-brand-deep' : 'text-ink')}>
                        {s.title}
                      </span>
                      <span className="block text-[11px] leading-snug text-ink-muted">{s.hint}</span>
                    </span>
                  </button>
                </li>
              );
            })}
          </ol>
          <div className="mt-3 border-t border-[#F0EDF8] pt-3">
            <div className="h-1.5 overflow-hidden rounded-full bg-[#F1EFF8]">
              <div
                className="h-full rounded-full bg-brand transition-all duration-300"
                style={{ width: `${((step + 1) / steps.length) * 100}%` }}
              />
            </div>
            <p className="mt-2 text-[11px] text-ink-muted">Step {step + 1} of {steps.length}</p>
          </div>
        </aside>

        <FormProvider {...methods}>
          <form onSubmit={handleSubmit(onSubmit)} noValidate>
            <Card>
              {step === 0 && (
                <div>
                  <SectionTitle title="Personal information" subtitle="Legal name and how we reach this person." />
                  <FieldGroup>
                    <Input label="First name" placeholder="Brian" required error={formState.errors.firstName?.message} {...register('firstName')} />
                    <Input label="Last name" placeholder="Otieno" required error={formState.errors.lastName?.message} {...register('lastName')} />
                    <Input label="Email address" type="email" placeholder="brian.otieno@company.co.ke" required error={formState.errors.email?.message} {...register('email')} />
                    <Input label="Phone number" placeholder="+254 712 345 678" required error={formState.errors.phone?.message} {...register('phone')} />
                    <Input label="Date of birth" type="date" required error={formState.errors.dob?.message} {...register('dob')} />
                    <Select label="Gender" required placeholder="Select gender" options={['Male', 'Female', 'Prefer not to say']} error={formState.errors.gender?.message} {...register('gender')} />
                    <Input label="Nationality" placeholder="Kenyan" required error={formState.errors.nationality?.message} {...register('nationality')} />
                    <Input label="County / region" placeholder="Nairobi" error={formState.errors.county?.message} {...register('county')} />
                  </FieldGroup>
                  <div className="mt-4">
                    <Textarea label="Residential address" rows={3} placeholder="Kileleshwa, Nairobi" required error={formState.errors.address?.message} {...register('address')} />
                  </div>
                </div>
              )}

              {step === 1 && (
                <div>
                  <SectionTitle title="Employment details" subtitle="Where this person sits in the organisation." />
                  <FieldGroup>
                    <Input label="Employee ID" placeholder="STG-0251" required error={formState.errors.employeeId?.message} {...register('employeeId')} />
                    <Select label="Department" required placeholder="Select department" options={departments.map((department) => ({ value: String(department.id), label: department.name }))} error={formState.errors.departmentId?.message || departmentsError} {...register('departmentId')} />
                    <Input label="Position / job title" placeholder="Senior Frontend Engineer" required error={formState.errors.position?.message} {...register('position')} />
                    <Select label="Employment type" required options={['Full-time', 'Part-time', 'Contract', 'Internship']} error={formState.errors.employmentType?.message} {...register('employmentType')} />
                    <Input label="Joining date" type="date" required error={formState.errors.joiningDate?.message} {...register('joiningDate')} />
                    <Input label="Reporting manager" placeholder="Kevin Ochieng" error={formState.errors.manager?.message} {...register('manager')} />
                    <Input label="Work location" placeholder="Nairobi HQ" required error={formState.errors.location?.message} {...register('location')} />
                  </FieldGroup>
                  <p className="mt-4 rounded-xl bg-[#FBFAFE] px-4 py-3 text-[12px] leading-relaxed text-ink-muted ring-1 ring-inset ring-[#ECE9F6]">
                    New employees start on <strong className="text-ink">probation</strong> by default. HR can convert
                    them to active after the probation review.
                  </p>
                </div>
              )}

              {step === 2 && (
                <div>
                  <SectionTitle title="Salary & benefits" subtitle="Figures are monthly KES unless you choose otherwise." />
                  <FieldGroup>
                    <Input label="Basic salary (KES)" type="number" min="0" step="1000" placeholder="195000" required error={formState.errors.basicSalary?.message} {...register('basicSalary')} />
                    <Input label="Allowances (KES)" type="number" min="0" step="500" placeholder="30000" error={formState.errors.allowances?.message} {...register('allowances')} />
                    <Select label="Salary frequency" required options={['Monthly', 'Bi-weekly', 'Weekly']} error={formState.errors.salaryFrequency?.message} {...register('salaryFrequency')} />
                    <Input label="Gross (calculated)" readOnly value={currency(Number(values.basicSalary || 0) + Number(values.allowances || 0))} className="bg-[#FBFAFE] font-semibold" />
                  </FieldGroup>
                  <div className="mt-4">
                    <Textarea label="Benefits" rows={3} placeholder="Medical (AAR Bronze), Pension 8%, Learning budget" {...register('benefits')} />
                  </div>
                  <div className="mt-4 rounded-xl border border-warning/25 bg-warning/[0.06] px-4 py-3">
                    <p className="text-[12px] font-semibold text-[#B45309]">Statutory deductions are calculated by the payroll engine</p>
                    <p className="mt-1 text-[12px] leading-relaxed text-ink-muted">
                      PAYE, NSSF, SHA and the Affordable Housing Levy depend on current KRA and statutory schedules.
                      They will be computed on the backend for each payroll run — this form only captures gross pay.
                    </p>
                  </div>
                </div>
              )}

              {step === 3 && (
                <div>
                  <SectionTitle title="Emergency contact" subtitle="One person we can call in an emergency." />
                  <FieldGroup>
                    <Input label="Contact name" placeholder="Esther Mwangi" required error={formState.errors.emergencyName?.message} {...register('emergencyName')} />
                    <Input label="Relationship" placeholder="Mother" required error={formState.errors.emergencyRelationship?.message} {...register('emergencyRelationship')} />
                    <Input label="Phone number" placeholder="+254 715 667 233" required error={formState.errors.emergencyPhone?.message} {...register('emergencyPhone')} />
                  </FieldGroup>

                  <div className="mt-6 rounded-2xl border border-[#ECE9F6] bg-[#FBFAFE] p-4">
                    <div className="flex items-center justify-between gap-2">
                      <h4 className="text-[13px] font-semibold text-ink">Registration summary</h4>
                      <Badge tone="brand">Review before saving</Badge>
                    </div>
                    <div className="mt-4 flex items-center gap-3">
                      <Avatar name={`${values.firstName} ${values.lastName}`} size="lg" />
                      <div className="min-w-0">
                        <p className="truncate text-[15px] font-bold text-ink">{values.firstName} {values.lastName || '—'}</p>
                        <p className="truncate text-[12.5px] text-ink-muted">{values.position || 'Position not set'} · {values.department || 'Department not set'}</p>
                      </div>
                    </div>
                    <dl className="mt-4 grid gap-x-6 gap-y-2.5 sm:grid-cols-2">
                      {[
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
                      ].map(([label, value]) => (
                        <div key={label} className="flex items-baseline justify-between gap-3 border-b border-dashed border-[#E6E2F3] pb-1.5">
                          <dt className="text-[11.5px] text-ink-muted">{label}</dt>
                          <dd className="truncate text-[12.5px] font-medium text-ink">{value || '—'}</dd>
                        </div>
                      ))}
                    </dl>
                  </div>
                </div>
              )}
            </Card>

            <div className="mt-4 flex flex-col-reverse gap-2 sm:flex-row sm:items-center sm:justify-between">
              <Button type="button" variant="ghost" onClick={back} disabled={step === 0} icon={ArrowLeft}>
                Back
              </Button>
              <div className="flex flex-col-reverse gap-2 sm:flex-row">
                <Button type="button" variant="outline" as={Link} to="/app/employees">Cancel</Button>
                {step < steps.length - 1 ? (
                  <Button type="button" onClick={next} iconRight={ArrowRight}>Continue</Button>
                ) : (
                  <Button type="submit" icon={CheckCircle2} loading={submitting}>Create employee</Button>
                )}
              </div>
            </div>
          </form>
        </FormProvider>
      </div>
    </div>
  );
}

function SectionTitle({ title, subtitle }) {
  return (
    <div className="mb-5 border-b border-[#F0EDF8] pb-4">
      <h3 className="text-[15px] font-semibold text-ink">{title}</h3>
      <p className="mt-1 text-[12.5px] text-ink-muted">{subtitle}</p>
    </div>
  );
}
