import { useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { authService } from '../../services/auth';
import Button from '../../components/common/Button';
import { PasswordInput } from '../../components/common/Input';
export default function ActivateInvitation() {
  const [params] = useSearchParams(); const [password, setPassword] = useState('');
  const [state, setState] = useState({ loading: false, message: '' });
  const submit = async (event) => { event.preventDefault(); setState({ loading: true, message: '' });
    try { const result = await authService.activateInvitation({ token: params.get('token'), password }); setState({ loading: false, message: result.message }); }
    catch (error) { setState({ loading: false, message: error.message || 'Could not activate this invitation.' }); }
  };
  return <section className="card mx-auto mt-10 max-w-lg p-8"><h1 className="text-2xl font-bold text-ink">Accept your invitation</h1><p className="mt-2 text-sm text-ink-muted">Choose a password to activate your account.</p><form onSubmit={submit} className="mt-5 space-y-4"><PasswordInput label="New password" value={password} onChange={(event) => setPassword(event.target.value)} autoComplete="new-password" required minLength={8} /><Button type="submit" loading={state.loading} disabled={!params.get('token')}>Activate account</Button></form>{state.message && <p className="mt-4 text-sm text-ink-muted">{state.message} <Link to="/login" className="link">Sign in</Link></p>}</section>;
}
