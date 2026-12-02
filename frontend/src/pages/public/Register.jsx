import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { Link } from 'react-router-dom';
import { ArrowRight, ShieldCheck } from 'lucide-react';
import { Checkbox } from '../../components/common/Input';
import Button from '../../components/common/Button';
import { useAuth } from '../../context/AuthContext';
import { useUI } from '../../context/UIContext';
import { registerSchema } from './register/registerSchema';
import VerifyNotice from './register/VerifyNotice';
import { AdminAccountFields, OrganisationFields } from './register/SignupFields';
import OnboardingSteps from './register/OnboardingSteps';

const TERMS = 'I agree to the Terms of Service and Privacy Policy, and understand payroll figures are '
  + 'illustrative until my organisation is verified.';

/** Company sign-up: creates the organisation and its first administrator. */
export default function Register() {
  const { register: createAccount } = useAuth();
  const { toast } = useUI();
  const [result, setResult] = useState(null);
  const [submitting, setSubmitting] = useState(false);
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm({
    resolver: zodResolver(registerSchema),
    defaultValues: { size: '', industry: '', terms: false },
  });

  const onSubmit = async (values) => {
    setSubmitting(true);
    try {
      const response = await createAccount({
        companyName: values.company, companySize: values.size, industry: values.industry,
        fullName: values.name, email: values.email, password: values.password,
      });
      setResult(response);
      toast.success('Check your email to verify your account.', 'Workspace created');
    } catch { /* surfaced through auth context */ }
    finally { setSubmitting(false); }
  };

  return (
    <div className="w-full max-w-[560px]">
      <div className="mb-6">
        <p
          className={'inline-flex items-center gap-1.5 rounded-full bg-brand-pale px-3 py-1 text-[11px] '
            + 'font-semibold text-brand-deep'}
        >
          <ShieldCheck size={12} /> 14-day trial · no card required
        </p>
        <h1 className="mt-3 text-[26px] font-bold tracking-tight text-ink">Start your workspace</h1>
        <p className="mt-1.5 text-[13.5px] text-ink-muted">
          Set up Watucore for your organisation. You can invite the rest of your team once you are in.
        </p>
      </div>

      {result ? <VerifyNotice result={result} /> : (
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-5" noValidate>
          <OrganisationFields register={register} errors={errors} />
          <AdminAccountFields register={register} errors={errors} />
          <div>
            <Checkbox label={<>{TERMS}</>} error={errors.terms?.message} {...register('terms')} />
            <Button type="submit" size="lg" fullWidth loading={submitting} iconRight={ArrowRight}
              className="mt-4">
              Create workspace
            </Button>
            <p className="mt-3 text-center text-[12.5px] text-ink-muted">
              Already have an account?{' '}
              <Link to="/login" className="font-semibold text-brand hover:underline">Sign in</Link>
            </p>
          </div>
        </form>
      )}

      <OnboardingSteps />
    </div>
  );
}
