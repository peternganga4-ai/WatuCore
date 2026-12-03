import { Link, useLocation } from 'react-router-dom';
import { ChevronRight, Home } from 'lucide-react';
import cn from '../../utils/cn';
import { useAuth } from '../../context/AuthContext';
import { homePath } from '../../utils/permissions';

const LABELS = {
  app: 'Workspace', dashboard: 'Dashboard', employees: 'Employees', new: 'Add Employee',
  attendance: 'Attendance', leave: 'Leave Management', payroll: 'Payroll', recruitment: 'Recruitment',
  performance: 'Performance', reports: 'Reports & Analytics', settings: 'Settings',
  notifications: 'Notifications', profile: 'Employee Profile', help: 'Help & Support',
  announcements: 'Announcements', platform: 'Platform Overview',
};

export function Breadcrumbs({ className }) {
  const { pathname } = useLocation();
  const { role } = useAuth();
  const parts = pathname.split('/').filter(Boolean);
  return (
    <nav aria-label="Breadcrumb" className={cn('flex items-center gap-1.5 text-[12px] text-ink-muted', className)}>
      <Link to={homePath(role)} className="inline-flex items-center gap-1 hover:text-brand transition">
        <Home size={13} /> Home
      </Link>
      {parts.slice(1).map((part, i, arr) => {
        const to = `/${parts.slice(0, i + 2).join('/')}`;
        const label = LABELS[part] || part.replace(/-/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase());
        const last = i === arr.length - 1;
        return (
          <span key={to} className="inline-flex items-center gap-1.5 min-w-0">
            <ChevronRight size={12} className="opacity-50 shrink-0" />
            {last ? (
              <span className="truncate font-medium text-ink">{label}</span>
            ) : (
              <Link to={to} className="truncate hover:text-brand transition">{label}</Link>
            )}
          </span>
        );
      })}
    </nav>
  );
}

export default function PageHeader({ title, description, actions, breadcrumbs = true, children, className }) {
  return (
    <div className={cn('mb-6', className)}>
      {breadcrumbs && <Breadcrumbs className="mb-3" />}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
        <div className="min-w-0">
          <h1 className="text-[22px] sm:text-[26px] font-bold tracking-tight text-ink leading-tight">{title}</h1>
          {description && <p className="mt-1.5 text-[13.5px] text-ink-muted max-w-2xl">{description}</p>}
        </div>
        {actions && <div className="flex flex-wrap items-center gap-2 shrink-0">{actions}</div>}
      </div>
      {children}
    </div>
  );
}
