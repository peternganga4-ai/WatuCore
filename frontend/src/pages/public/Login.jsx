import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { useState } from 'react';
import { Mail, ArrowRight, AlertCircle } from 'lucide-react';
import { Input, PasswordInput, Checkbox } from '../../components/common/Input';
import Button from '../../components/common/Button';
import { useAuth } from '../../context/AuthContext';
import { landingPath } from '../../utils/permissions';
const schema = z.object({ email: z.string().email('Enter a valid email address'), password: z.string().min(1, 'Password is required'), remember: z.boolean().optional() });
export default function Login() {
  const { login, error, clearError } = useAuth(); const navigate = useNavigate(); const location = useLocation();
  const [submitting, setSubmitting] = useState(false);
  const { register, handleSubmit, formState: { errors } } = useForm({ resolver: zodResolver(schema), defaultValues: { email: '', password: '', remember: true } });
  const onSubmit = async (values) => { clearError(); setSubmitting(true); try { const account = await login(values); navigate(landingPath(account?.role, location.state?.from), { replace: true }); } catch { /* surfaced through auth context */ } finally { setSubmitting(false); } };
  return <div><h1 className="text-[26px] font-bold tracking-tight text-ink">Welcome back</h1><p className="mt-1.5 text-[13.5px] text-ink-muted">Sign in to your company workspace.</p>
    {error && <div role="alert" className="mt-5 flex items-start gap-2.5 rounded-xl border border-danger/20 bg-danger/5 px-3.5 py-3"><AlertCircle size={16} className="mt-0.5 shrink-0 text-danger" /><p className="text-[12.5px] leading-snug text-danger">{error}</p></div>}
    <form onSubmit={handleSubmit(onSubmit)} className="mt-6 space-y-4" noValidate><Input label="Email address" type="email" placeholder="you@company.co.ke" icon={Mail} autoComplete="email" error={errors.email?.message} {...register('email')} /><PasswordInput label="Password" autoComplete="current-password" error={errors.password?.message} {...register('password')} /><Checkbox label="Remember me" {...register('remember')} /><Button type="submit" fullWidth size="lg" loading={submitting} iconRight={ArrowRight}>Sign in</Button></form>
    <p className="mt-6 text-center text-[13px] text-ink-muted">New to Watucore? <Link to="/register" className="link">Create a company account</Link></p>
  </div>;
}

