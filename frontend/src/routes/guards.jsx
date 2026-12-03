import { Navigate, Outlet, useLocation, Link } from 'react-router-dom';
import { ShieldAlert, ArrowLeft } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { canAccess, homePath, ROLE_LABELS } from '../utils/permissions';
import Button from '../components/common/Button';
import { Loader } from '../components/common/Spinner';
export const CHANGE_PASSWORD_PATH = '/app/change-password';

export function RequireAuth() {
  const { isAuthenticated, isRestoring, user } = useAuth();
  const location = useLocation();
  if (isRestoring) return <Loader label="Restoring your session…" />;
  if (!isAuthenticated) return <Navigate to="/login" replace state={{ from: location.pathname }} />;
  // UX only: the API itself refuses other requests until a reset password is replaced.
  if (user?.mustChangePassword && location.pathname !== CHANGE_PASSWORD_PATH) {
    return <Navigate to={CHANGE_PASSWORD_PATH} replace />;
  }
  return <Outlet />;
}
export function RequireRole() {
  const { role } = useAuth(); const { pathname } = useLocation();
  // Usability only: the API enforces every permission itself.
  if (!canAccess(role, pathname)) {
    return (
      <div className="card max-w-lg mx-auto mt-10 p-8 text-center">
        <div className="mx-auto grid h-14 w-14 place-items-center rounded-2xl bg-warning/10 text-warning">
          <ShieldAlert size={24} />
        </div>
        <h2 className="mt-4 text-lg font-bold text-ink">You don’t have access to this area</h2>
        <p className="mt-2 text-[13.5px] leading-relaxed text-ink-muted">
          This page is restricted to other roles. Your current role is{' '}
          <strong className="text-ink">{ROLE_LABELS[role]}</strong>. Ask your administrator to review
          your permissions.
        </p>
        <div className="mt-6 flex justify-center gap-2">
          <Button variant="outline" as={Link} to={homePath(role)} icon={ArrowLeft}>Back to dashboard</Button>
          <Button as={Link} to="/app/help">Request access</Button>
        </div>
      </div>
    );
  }
  return <Outlet />;
}
export function RedirectIfAuthed({ children }) {
  const { isAuthenticated, isRestoring, role } = useAuth();
  if (isRestoring) return <Loader label="Restoring your session…" />;
  return isAuthenticated ? <Navigate to={homePath(role)} replace /> : children;
}
export function HomeRedirect() {
  const { role } = useAuth();
  return <Navigate to={homePath(role)} replace />;
}
