import { Link } from 'react-router-dom';

/**
 * Shown after sign-up. The verification link appears only when the API returns a
 * token, which it does in development; production sends the link by email.
 */
export default function VerifyNotice({ result }) {
  return (
    <div className="card p-5">
      <h2 className="font-semibold text-ink">Verify your email to continue</h2>
      <p className="mt-2 text-sm text-ink-muted">{result.message}</p>
      {result.verificationToken && (
        <Link className="mt-3 inline-block font-semibold text-brand"
          to={`/verify-email?token=${encodeURIComponent(result.verificationToken)}`}>
          Verify this development account
        </Link>
      )}
      <p className="mt-4 text-sm text-ink-muted">
        After verification, <Link to="/login" className="link">sign in</Link> with your email and password.
      </p>
    </div>
  );
}
