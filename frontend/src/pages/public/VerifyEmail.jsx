import { useEffect, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { authService } from '../../services/auth';
import Button from '../../components/common/Button';
export default function VerifyEmail() {
  const [params] = useSearchParams(); const [state, setState] = useState({ loading: true, message: '' });
  useEffect(() => {
    const token = params.get('token');
    if (!token) { setState({ loading: false, message: 'The verification link is missing its token.' }); return; }
    authService.verifyEmail(token).then((result) => setState({ loading: false, message: result.message }))
      .catch((error) => setState({ loading: false, message: error.message || 'This verification link is invalid or expired.' }));
  }, [params]);
  return <section className="card mx-auto mt-10 max-w-lg p-8 text-center"><h1 className="text-2xl font-bold text-ink">Verify your email</h1><p className="mt-3 text-sm text-ink-muted">{state.loading ? 'Checking your verification link…' : state.message}</p>{!state.loading && <Button as={Link} to="/login" className="mt-6">Continue to sign in</Button>}</section>;
}
