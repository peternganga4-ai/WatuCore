import { useState } from 'react';
import { Link } from 'react-router-dom';
import { authService } from '../../services/auth';
import { useAuth } from '../../context/AuthContext';
import { useUI } from '../../context/UIContext';
import Button from '../../components/common/Button';
import { PasswordInput } from '../../components/common/Input';
import { passwordPolicyError, PASSWORD_HINT } from '../../utils/passwordPolicy';

/**
 * Change the signed-in user's password. Also the mandatory stop after an admin
 * reset: the backend refuses other requests until this succeeds (it is the
 * authority), and RequireAuth routes the user here.
 */
export default function ChangePasswordPage() {
  const { user, logout } = useAuth();
  const { toast } = useUI();
  const forced = Boolean(user?.mustChangePassword);
  const [values, setValues] = useState({ current: '', next: '', confirm: '' });
  const [errors, setErrors] = useState({});
  const [submitting, setSubmitting] = useState(false);
  const set = (field) => (event) => setValues((prev) => ({ ...prev, [field]: event.target.value }));

  const validate = () => {
    const found = {};
    if (!values.current) found.current = 'Enter your current password';
    // Mirrors the server policy for quick feedback; the server's check decides.
    const policyError = passwordPolicyError(values.next);
    if (policyError) found.next = policyError;
    else if (values.next === values.current) found.next = 'Choose a password different from the current one';
    if (values.confirm !== values.next) found.confirm = 'Passwords do not match';
    return found;
  };

  const submit = async (event) => {
    event.preventDefault();
    if (submitting) return;
    const found = validate();
    setErrors(found);
    if (Object.keys(found).length) return;
    setSubmitting(true);
    try {
      await authService.changePassword({ currentPassword: values.current, newPassword: values.next });
      // The server has ended every session, this one included: sign in again.
      toast.success('Password changed. Sign in with your new password.', 'Password updated');
      await logout();
    } catch (error) {
      setErrors({
        current: error.errors?.currentPassword?.[0],
        next: error.errors?.newPassword?.[0],
        form: error.errors ? undefined : error.message,
      });
      setSubmitting(false);
    }
  };

  return (
    <section className="card mx-auto mt-10 max-w-lg p-8">
      <h1 className="text-2xl font-bold text-ink">{forced ? 'Choose a new password' : 'Change password'}</h1>
      <p className="mt-2 text-sm text-ink-muted">
        {forced
          ? 'Your password was reset by an administrator. Choose your own password to continue.'
          : 'You will be signed out everywhere and asked to sign in with the new password.'}
      </p>
      <form onSubmit={submit} className="mt-5 space-y-4" noValidate>
        <PasswordInput label="Current password" value={values.current} onChange={set('current')}
          error={errors.current} autoComplete="current-password" required />
        <PasswordInput label="New password" placeholder={PASSWORD_HINT} value={values.next}
          onChange={set('next')} error={errors.next} autoComplete="new-password" required />
        <PasswordInput label="Confirm new password" placeholder="Repeat password" value={values.confirm}
          onChange={set('confirm')} error={errors.confirm} autoComplete="new-password" required />
        {errors.form && <p role="alert" className="text-sm text-danger">{errors.form}</p>}
        <div className="flex items-center gap-3">
          <Button type="submit" loading={submitting}>Update password</Button>
          {forced
            ? <button type="button" onClick={logout} className="link text-[13px]">Sign out</button>
            : <Link to="/app/profile" className="link text-[13px]">Cancel</Link>}
        </div>
      </form>
    </section>
  );
}
