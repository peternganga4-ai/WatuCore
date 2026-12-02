import { Building2, User, Info } from 'lucide-react';
import { Input, PasswordInput, Select } from '../../../components/common/Input';
import { PASSWORD_HINT } from '../../../utils/passwordPolicy';
import { INDUSTRIES, SIZES } from './registerSchema';

const HEADING = 'flex items-center gap-2 text-[13px] font-bold uppercase tracking-wide text-ink-muted';

/** Company details for the new workspace. */
export function OrganisationFields({ register, errors }) {
  return (
    <section className="card p-5">
      <h2 className={HEADING}>
        <Building2 size={14} /> Organisation
      </h2>
      <div className="mt-4 grid gap-4 sm:grid-cols-2">
        <Input label="Company name" placeholder="Savanna Tech Ltd" error={errors.company?.message}
          {...register('company')} />
        <Select label="Team size" error={errors.size?.message} {...register('size')}>
          <option value="">Select size</option>
          {SIZES.map((s) => <option key={s} value={s}>{s}</option>)}
        </Select>
        <Select label="Industry" error={errors.industry?.message} {...register('industry')}
          className={'sm:col-span-2'}
        >
          <option value="">Select industry</option>
          {INDUSTRIES.map((s) => <option key={s} value={s}>{s}</option>)}
        </Select>
      </div>
    </section>
  );
}

/** The first administrator's login; the server always assigns the company-admin role. */
export function AdminAccountFields({ register, errors }) {
  return (
    <section className="card p-5">
      <h2 className={HEADING}>
        <User size={14} /> Your admin account
      </h2>
      <div className="mt-4 grid gap-4 sm:grid-cols-2">
        <Input label="Full name" placeholder="Amina Wanjiru" error={errors.name?.message}
          {...register('name')} />
        <Input label="Work email" type="email" placeholder="you@company.co.ke" error={errors.email?.message}
          {...register('email')} />
        <PasswordInput label="Password" placeholder={PASSWORD_HINT} error={errors.password?.message}
          {...register('password')} />
        <PasswordInput label="Confirm password" placeholder="Repeat password" error={errors.confirm?.message}
          {...register('confirm')} />
      </div>
      <p
        className={'mt-3 flex items-start gap-2 rounded-lg bg-surface p-3 text-[12px] leading-relaxed '
          + 'text-ink-muted'}
      >
        <Info size={14} className="mt-0.5 shrink-0 text-brand" />
        <span>
          New accounts are created with the <strong className="text-ink">Company Administrator</strong> role.
          Payroll and employee records can only be accessed after your organisation is verified.
        </span>
      </p>
    </section>
  );
}
