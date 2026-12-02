import { useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { authService } from '../../services/auth';
import Button from '../../components/common/Button';
import { PasswordInput } from '../../components/common/Input';
import { passwordPolicyError, PASSWORD_HINT } from '../../utils/passwordPolicy';

/** Lets an invited user choose their first password and activate the account. */
export default function ActivateInvitation() {
  const [params] = useSearchParams();
  const [password, setPassword] = useState('');
  const [confirm, setConfirm] = useState('');
  const [fieldErrors, setFieldErrors] = useState({});
  const [state, setState] = useState({ loading: false, message: '' });

  const validate = () => {
    const errors = {};
    const policyError = passwordPolicyError(password);
    if (policyError) errors.password = policyError;
    if (confirm !== password) errors.confirm = 'Passwords do not match';
    return errors;
  };

  const submit = async (event) => {
    event.preventDefault();
    if (state.loading) return;
    const errors = validate();
    setFieldErrors(errors);
    if (Object.keys(errors).length) return;
    setState({ loading: true, message: '' });
    try {
      // Only the link's token identifies the account; role and employee come from the server.
      const result = await authService.activateInvitation({ token: params.get('token'), password });
      setState({ loading: false, message: result.message });
    } catch (error) {
      // The backend's policy check is authoritative; show its field message when present.
      if (error.errors?.password) setFieldErrors({ password: error.errors.password[0] });
      setState({ loading: false, message: error.message || 'Could not activate this invitation.' });
    }
  };

  return (
    <section className="card mx-auto mt-10 max-w-lg p-8">
      <h1 className="text-2xl font-bold text-ink">Accept your invitation</h1>
      <p className="mt-2 text-sm text-ink-muted">Choose a password to activate your account.</p>
      <form onSubmit={submit} className="mt-5 space-y-4" noValidate>
        <PasswordInput
          label="New password"
          placeholder={PASSWORD_HINT}
          value={password}
          onChange={(event) => setPassword(event.target.value)}
          error={fieldErrors.password}
          autoComplete="new-password"
          required
        />
        <PasswordInput
          label="Confirm password"
          placeholder="Repeat password"
          value={confirm}
          onChange={(event) => setConfirm(event.target.value)}
          error={fieldErrors.confirm}
          autoComplete="new-password"
          required
        />
        <Button type="submit" loading={state.loading} disabled={!params.get('token')}>
          Activate account
        </Button>
      </form>
      {state.message && (
        <p className="mt-4 text-sm text-ink-muted">
          {state.message} <Link to="/login" className="link">Sign in</Link>
        </p>
      )}
    </section>
  );
}
