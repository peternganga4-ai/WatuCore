import { X, Building2 } from 'lucide-react';
import Logo from '../common/Logo';
import { homePath, NAV_BY_ROLE } from '../../utils/permissions';
import { useAuth } from '../../context/AuthContext';
import { useTenant } from '../../context/TenantContext';
import { useUI } from '../../context/UIContext';
import { useNotifications } from '../../context/NotificationContext';
import SidebarNav from './sidebar/SidebarNav';
import SidebarFooter from './sidebar/SidebarFooter';

const ORG_CARD = 'flex items-center gap-2.5 rounded-xl bg-white/[0.07] border border-white/10 px-3 py-2.5';
const ORG_ICON = 'grid h-8 w-8 shrink-0 place-items-center rounded-lg bg-brand-light/25 text-brand-light';
const CLOSE = 'rounded-lg p-1.5 text-white/60 hover:bg-white/10 hover:text-white transition';

/** Violet app sidebar: fixed on desktop, a slide-in drawer on mobile. */
export default function Sidebar({ mobile = false, onNavigate, pendingLeave = 0 }) {
  const { user, logout, role } = useAuth();
  const { org } = useTenant();
  const { setSidebarOpen } = useUI();
  const { unreadCount } = useNotifications();

  // Unknown roles fall back to the most restricted menu.
  const groups = NAV_BY_ROLE[role] || NAV_BY_ROLE.employee;
  const badges = { notifications: unreadCount, leave: pendingLeave };

  const close = () => onNavigate?.() ?? setSidebarOpen(false);

  const content = (
    <div className="flex h-full flex-col bg-brand-deep text-white/90">
      <div className="flex items-center justify-between px-5 h-16 shrink-0 border-b border-white/10">
        <Logo to={homePath(role)} inverted orgName={org.shortName || org.name.split(' ')[0]} />
        {mobile && (
          <button onClick={close} className={CLOSE} aria-label="Close menu">
            <X size={18} />
          </button>
        )}
      </div>

      <div className="px-4 pt-4">
        <div className={ORG_CARD}>
          <span className={ORG_ICON}>
            <Building2 size={15} />
          </span>
          <div className="min-w-0">
            <p className="truncate text-[12.5px] font-semibold text-white leading-tight">{org.name}</p>
            <p className="truncate text-[10.5px] text-white/45 mt-0.5">{org.plan} plan · {org.currency}</p>
          </div>
        </div>
      </div>

      <SidebarNav groups={groups} badges={badges} onNavigate={close} />
      <SidebarFooter user={user} role={role} logout={logout} close={close} />
    </div>
  );

  return (
    <>
      <aside className="hidden lg:flex w-[264px] shrink-0 h-screen sticky top-0">{content}</aside>

      {mobile && (
        <div className="fixed inset-0 z-[90] lg:hidden">
          <div
            className="absolute inset-0 bg-brand-deep/50 backdrop-blur-[2px] animate-fade-in"
            onClick={close} />
          <div className="relative h-full w-[280px] max-w-[85vw] shadow-pop animate-slide-in">{content}</div>
        </div>
      )}
    </>
  );
}
