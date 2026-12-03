import { Link } from 'react-router-dom';
import { Compass, ArrowLeft, LifeBuoy } from 'lucide-react';
import Button from '../../components/common/Button';
import Logo from '../../components/common/Logo';
import { useAuth } from '../../context/AuthContext';
import { homePath } from '../../utils/permissions';

export default function NotFound() {
  const { role } = useAuth();
  return (
    <div className="grid min-h-screen place-items-center bg-surface px-6">
      <div className="w-full max-w-md text-center">
        <div className="flex justify-center"><Logo /></div>
        <div className="mx-auto mt-8 grid h-16 w-16 place-items-center rounded-2xl bg-brand-pale text-brand">
          <Compass size={28} />
        </div>
        <p className="mt-5 text-[44px] font-extrabold leading-none tracking-tight text-brand-deep">404</p>
        <h1 className="mt-2 text-lg font-bold text-ink">We couldn’t find that page</h1>
        <p className="mt-2 text-[13.5px] leading-relaxed text-ink-muted">
          The link may be broken, or the page may have moved. Check the address, or head back to
          your dashboard.
        </p>
        <div className="mt-6 flex flex-wrap justify-center gap-2">
          <Button as={Link} to={homePath(role)} icon={ArrowLeft}>Back to dashboard</Button>
          <Button as={Link} to="/" variant="outline" icon={LifeBuoy}>Go to homepage</Button>
        </div>
      </div>
    </div>
  );
}
