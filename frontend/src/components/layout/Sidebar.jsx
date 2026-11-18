import { NavLink, Link } from 'react-router-dom';
import { X, LogOut, Building2, Sparkles } from 'lucide-react';
import cn from '../../utils/cn';
import Logo from '../common/Logo';
import Avatar from '../common/Avatar';
import Icon from './Icon';
import { NAV_BY_ROLE, ROLE_LABELS } from '../../utils/permissions';
import { useAuth } from '../../context/AuthContext';
import { useTenant } from '../../context/TenantContext';
import { useUI } from '../../context/UIContext';
import { useNotifications } from '../../context/NotificationContext';

export default function Sidebar({ mobile = false, onNavigate }) {
  const { user, logout, role } = useAuth();
  const { org } = useTenant();
  const { setSidebarOpen } = useUI();
  const { unreadCount } = useNotifications();

  const groups = NAV_BY_ROLE[role] || NAV_BY_ROLE.employee;
  const badges = { notifications: unreadCount, leave: 5 };

  const close = () => onNavigate?.() ?? setSidebarOpen(false);

  const content = (
    <div className="flex h-full flex-col bg-brand-deep text-white/90">
      <div className="flex items-center justify-between px-5 h-16 shrink-0 border-b border-white/10">
        <Logo to="/app/dashboard" inverted orgName={org.shortName || org.name.split(' ')[0]} />
        {mobile && (
          <button onClick={close} className="rounded-lg p-1.5 text-white/60 hover:bg-white/10 hover:text-white transition" aria-label="Close menu">
            <X size={18} />
          </button>
        )}
      </div>

      <div className="px-4 pt-4">
        <div className="flex items-center gap-2.5 rounded-xl bg-white/[0.07] border border-white/10 px-3 py-2.5">
          <span className="grid h-8 w-8 shrink-0 place-items-center rounded-lg bg-brand-light/25 text-brand-light">
            <Building2 size={15} />
          </span>
          <div className="min-w-0">
            <p className="truncate text-[12.5px] font-semibold text-white leading-tight">{org.name}</p>
            <p className="truncate text-[10.5px] text-white/45 mt-0.5">{org.plan} plan · {org.currency}</p>
          </div>
        </div>
      </div>

      <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-5" aria-label="Main navigation">
        {groups.map((group) => (
          <div key={group.label}>
            <p className="px-3 mb-1.5 text-[10px] font-bold uppercase tracking-[0.14em] text-white/35">
              {group.label}
            </p>
            <ul className="space-y-0.5">
              {group.items.map((item) => {
                const badgeCount = item.badge ? badges[item.badge] : 0;
                return (
                  <li key={item.to}>
                    <NavLink
                      to={item.to}
                      onClick={close}
                      className={({ isActive }) =>
                        cn(
                          'group relative flex items-center gap-2.5 rounded-lg px-3 py-2.5 text-[13px] font-medium transition-all duration-200',
                          isActive
                            ? 'bg-white text-brand-deep shadow-[0_6px_16px_-10px_rgba(0,0,0,.6)]'
                            : 'text-white/70 hover:bg-white/[0.08] hover:text-white'
                        )
                      }
                    >
                      {({ isActive }) => (
                        <>
                          <Icon name={item.icon} size={17} strokeWidth={2} className={isActive ? 'text-brand' : ''} />
                          <span className="flex-1 truncate">{item.label}</span>
                          {badgeCount > 0 && (
                            <span className="rounded-full bg-brand px-1.5 py-0.5 text-[10px] font-bold leading-none text-white">
                              {badgeCount}
                            </span>
                          )}
                        </>
                      )}
                    </NavLink>
                  </li>
                );
              })}
            </ul>
          </div>
        ))}
      </nav>

      <div className="px-3 pb-3">
        <div className="mb-2 rounded-xl border border-brand-light/20 bg-gradient-to-br from-brand/40 to-brand-light/10 p-3">
          <div className="flex items-center gap-1.5 text-[11px] font-semibold text-brand-light">
            <Sparkles size={12} /> {ROLE_LABELS[role]}
          </div>
          <p className="mt-1 text-[10.5px] leading-snug text-white/55">
            Roles decide what you can open. The API re-checks every request.
          </p>
        </div>
        <div className="flex items-center gap-2.5 rounded-xl px-2 py-2 hover:bg-white/[0.06] transition">
          <Avatar name={user?.name} size="sm" />
          <div className="min-w-0 flex-1">
            <p className="truncate text-[12.5px] font-semibold text-white leading-tight">{user?.name}</p>
            <p className="truncate text-[10.5px] text-white/45">{user?.title}</p>
          </div>
          <Link
            to="/login"
            onClick={async (e) => {
              e.preventDefault();
              close();
              await logout();
            }}
            className="rounded-lg p-1.5 text-white/50 hover:bg-white/10 hover:text-white transition"
            aria-label="Sign out"
            title="Sign out"
          >
            <LogOut size={15} />
          </Link>
        </div>
      </div>
    </div>
  );

  return (
    <>
      <aside className="hidden lg:flex w-[264px] shrink-0 h-screen sticky top-0">{content}</aside>

      {mobile && (
        <div className="fixed inset-0 z-[90] lg:hidden">
          <div className="absolute inset-0 bg-brand-deep/50 backdrop-blur-[2px] animate-fade-in" onClick={close} />
          <div className="relative h-full w-[280px] max-w-[85vw] shadow-pop animate-slide-in">{content}</div>
        </div>
      )}
    </>
  );
}
