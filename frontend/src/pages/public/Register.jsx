import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { Link } from 'react-router-dom';
import { Building2, User, Mail, Lock, CheckCircle2, Info, ArrowRight, ShieldCheck } from 'lucide-react';
import { Input, PasswordInput, Select, Checkbox } from '../../components/common/Input';
import Button from '../../components/common/Button';
import { useAuth } from '../../context/AuthContext';
import { useUI } from '../../context/UIContext';

const schema = z
  .object({
    company: z.string().min(2, 'Enter your company name'),
    size: z.string().min(1, 'Choose a team size'),
    industry: z.string().min(1, 'Choose an industry'),
    name: z.string().min(3, 'Enter your full name'),
    email: z.string().min(1, 'Work email is required').email('Enter a valid work email'),
    password: z
      .string()
      .min(8, 'Use at least 8 characters')
      .regex(/[A-Za-z]/, 'Include at least one letter')
      .regex(/[0-9]/, 'Include at least one number'),
    confirm: z.string().min(1, 'Confirm your password'),
    terms: z.literal(true, { errorMap: () => ({ message: 'Please accept the terms to continue' }) }),
  })
  .refine((v) => v.password === v.confirm, { message: 'Passwords do not match', path: ['confirm'] });

const SIZES = ['1–10 employees', '11–50 employees', '51–200 employees', '201–500 employees', '500+ employees'];
const INDUSTRIES = ['Technology', 'Financial services', 'Manufacturing', 'Retail & FMCG', 'Healthcare', 'Education', 'Logistics', 'Professional services'];

const steps = [
  { n: 1, title: 'Create your organisation', body: 'Company profile and workspace subdomain.' },
  { n: 2, title: 'Invite your team', body: 'Import staff by CSV or email invite.' },
  { n: 3, title: 'Configure payroll', body: 'Statutory lines, pay cycle and approvals.' },
];

export default function Register() {
  const { register: createAccount } = useAuth();
  const { toast } = useUI();
  const [result, setResult] = useState(null);
  const [submitting, setSubmitting] = useState(false);
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm({ resolver: zodResolver(schema), defaultValues: { size: '', industry: '', terms: false } });

  const onSubmit = async (values) => {
    setSubmitting(true);
    try {
      const response = await createAccount({ companyName: values.company, companySize: values.size, industry: values.industry, fullName: values.name, email: values.email, password: values.password });
      setResult(response);
      toast.success('Check your email to verify your account.', 'Workspace created');
    } catch { /* surfaced through auth context */ }
    finally { setSubmitting(false); }
  };

  return (
    <div className="w-full max-w-[560px]">
      <div className="mb-6">
        <p className="inline-flex items-center gap-1.5 rounded-full bg-brand-pale px-3 py-1 text-[11px] font-semibold text-brand-deep">
          <ShieldCheck size={12} /> 14-day trial · no card required
        </p>
        <h1 className="mt-3 text-[26px] font-bold tracking-tight text-ink">Start your workspace</h1>
        <p className="mt-1.5 text-[13.5px] text-ink-muted">
          Set up PeopleCore for your organisation. You can invite the rest of your team once you are in.
        </p>
      </div>

      {result ? (
        <div className="card p-5"><h2 className="font-semibold text-ink">Verify your email to continue</h2><p className="mt-2 text-sm text-ink-muted">{result.message}</p>{result.verificationToken && <Link className="mt-3 inline-block font-semibold text-brand" to={`/verify-email?token=${encodeURIComponent(result.verificationToken)}`}>Verify this development account</Link>}<p className="mt-4 text-sm text-ink-muted">After verification, <Link to="/login" className="link">sign in</Link> with your email and password.</p></div>
      ) : <form onSubmit={handleSubmit(onSubmit)} className="space-y-5" noValidate>
        <section className="card p-5">
          <h2 className="flex items-center gap-2 text-[13px] font-bold uppercase tracking-wide text-ink-muted">
            <Building2 size={14} /> Organisation
          </h2>
          <div className="mt-4 grid gap-4 sm:grid-cols-2">
            <Input label="Company name" placeholder="Savanna Tech Ltd" error={errors.company?.message} {...register('company')} />
            <Select label="Team size" error={errors.size?.message} {...register('size')}>
              <option value="">Select size</option>
              {SIZES.map((s) => <option key={s} value={s}>{s}</option>)}
            </Select>
            <Select label="Industry" error={errors.industry?.message} {...register('industry')} className="sm:col-span-2">
              <option value="">Select industry</option>
              {INDUSTRIES.map((s) => <option key={s} value={s}>{s}</option>)}
            </Select>
          </div>
        </section>

        <section className="card p-5">
          <h2 className="flex items-center gap-2 text-[13px] font-bold uppercase tracking-wide text-ink-muted">
            <User size={14} /> Your admin account
          </h2>
          <div className="mt-4 grid gap-4 sm:grid-cols-2">
            <Input label="Full name" placeholder="Amina Wanjiru" error={errors.name?.message} {...register('name')} />
            <Input label="Work email" type="email" placeholder="you@company.co.ke" error={errors.email?.message} {...register('email')} />
            <PasswordInput label="Password" placeholder="At least 8 characters" error={errors.password?.message} {...register('password')} />
            <PasswordInput label="Confirm password" placeholder="Repeat password" error={errors.confirm?.message} {...register('confirm')} />
          </div>
          <p className="mt-3 flex items-start gap-2 rounded-lg bg-surface p-3 text-[12px] leading-relaxed text-ink-muted">
            <Info size={14} className="mt-0.5 shrink-0 text-brand" />
            New accounts are created with the <strong className="text-ink">Company Administrator</strong> role.
            Payroll and employee records can only be accessed after your organisation is verified.
          </p>
        </section>

        <div>
          <Checkbox
            label={<>I agree to the Terms of Service and Privacy Policy, and understand payroll figures are illustrative until my organisation is verified.</>}
            error={errors.terms?.message}
            {...register('terms')}
          />
          <Button type="submit" size="lg" fullWidth loading={submitting} iconRight={ArrowRight} className="mt-4">
            Create workspace
          </Button>
          <p className="mt-3 text-center text-[12.5px] text-ink-muted">
            Already have an account?{' '}
            <Link to="/login" className="font-semibold text-brand hover:underline">Sign in</Link>
          </p>
        </div>
      </form>}

      <ol className="mt-7 grid gap-3 sm:grid-cols-3">
        {steps.map((s) => (
          <li key={s.n} className="rounded-xl border border-line bg-white/70 p-3">
            <p className="flex items-center gap-1.5 text-[12px] font-bold text-brand-deep">
              <CheckCircle2 size={13} className="text-brand" /> Step {s.n}
            </p>
            <p className="mt-1 text-[12px] font-semibold text-ink">{s.title}</p>
            <p className="text-[11.5px] leading-snug text-ink-muted">{s.body}</p>
          </li>
        ))}
      </ol>
    </div>
  );
}
