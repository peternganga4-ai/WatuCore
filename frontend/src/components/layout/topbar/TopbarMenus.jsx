import { useNavigate } from 'react-router-dom';
import { Bell, ChevronDown, User, Settings, LogOut, HelpCircle, Building2 } from 'lucide-react';
import Avatar from '../../common/Avatar';
import Dropdown from '../../common/Dropdown';
import { useAuth } from '../../../context/AuthContext';
import { useTenant } from '../../../context/TenantContext';
import { useNotifications } from '../../../context/NotificationContext';
import { ROLE_LABELS } from '../../../utils/permissions';

const ORG_BUTTON = 'hidden md:flex h-10 items-center gap-2 rounded-xl border border-[#E6E2F3] px-3 '
  + 'text-[12.5px] font-semibold text-ink hover:border-brand/40 transition';
const BELL = 'relative grid h-10 w-10 place-items-center rounded-xl text-ink-muted hover:bg-brand-pale '
  + 'hover:text-brand transition';
const BADGE = 'absolute right-2 top-2 grid h-4 min-w-4 place-items-center rounded-full bg-danger px-1 '
  + 'text-[9.5px] font-bold text-white ring-2 ring-white';

/** Organisation, notifications and account menus on the right of the top bar. */
export default function TopbarMenus() {
  const { user, role, logout } = useAuth();
  const { org } = useTenant();
  const { unreadCount, items } = useNotifications();
  const navigate = useNavigate();
  const unread = items.filter((n) => !n.read).slice(0, 4);

  return (
    <div className="ml-auto flex items-center gap-1.5">
      <Dropdown
        width="w-64"
        trigger={
          <button type="button" className={ORG_BUTTON}>
            <Building2 size={14} className="text-brand" />
            <span className="max-w-[120px] truncate">{org.name}</span>
          </button>
        }
        items={[{ label: 'Manage organisation', onClick: () => navigate('/app/settings') }]}
      />

      <Dropdown
        width="w-80"
        trigger={
          <span className={BELL}>
            <Bell size={18} />
            {unreadCount > 0 && <span className={BADGE}>{unreadCount}</span>}
          </span>
        }
        items={[
          { label: 'Recent notifications', disabled: true },
          ...(unread.length
            ? unread.map((n) => ({ label: n.title, onClick: () => navigate('/app/notifications') }))
            : [{ label: 'You are all caught up', disabled: true }]),
          { divider: true },
          { label: 'Open notifications centre', onClick: () => navigate('/app/notifications') },
        ]}
      />

      <Dropdown
        width="w-56"
        trigger={
          <span className="flex items-center gap-2 rounded-xl p-1 pr-2 hover:bg-brand-pale transition">
            <Avatar name={user?.name} size="sm" />
            <span className="hidden sm:block text-left leading-tight">
              <span className="block max-w-[110px] truncate text-[12.5px] font-semibold text-ink">
                {user?.name}
              </span>
              <span className="block text-[10.5px] text-ink-muted">{ROLE_LABELS[role]}</span>
            </span>
            <ChevronDown size={13} className="hidden sm:block text-ink-muted" />
          </span>
        }
        items={[
          { label: 'My profile', icon: User, onClick: () => navigate('/app/profile') },
          { label: 'Account settings', icon: Settings, onClick: () => navigate('/app/settings') },
          { label: 'Help & support', icon: HelpCircle, onClick: () => navigate('/app/help') },
          { divider: true },
          { label: 'Sign out', icon: LogOut, danger: true, onClick: () => logout() },
        ]}
      />
    </div>
  );
}
