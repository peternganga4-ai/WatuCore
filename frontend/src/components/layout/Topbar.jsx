import { Link, useNavigate } from 'react-router-dom';
import { Menu, Search, Bell, ChevronDown, User, Settings, LogOut, HelpCircle, Command } from 'lucide-react';
import { useEffect, useRef, useState } from 'react';
import Avatar from '../common/Avatar';
import Dropdown from '../common/Dropdown';
import cn from '../../utils/cn';
import { useAuth } from '../../context/AuthContext';
import { useUI } from '../../context/UIContext';
import { useTenant } from '../../context/TenantContext';
import { useNotifications } from '../../context/NotificationContext';
import { ROLE_LABELS } from '../../utils/permissions';
import { employeeService } from '../../services/employees';
import { relative } from '../../utils/format';
import { Building2 } from 'lucide-react';

export default function Topbar() {
  const { user, role, logout } = useAuth();
  const { setSidebarOpen } = useUI();
  const { org } = useTenant();
  const { unreadCount, items } = useNotifications();
  const navigate = useNavigate();

  const [query, setQuery] = useState('');
  const [focused, setFocused] = useState(false);
  const [results, setResults] = useState([]);
  const searchRef = useRef(null);

  useEffect(() => {
    const onKey = (e) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        searchRef.current?.focus();
      }
    };
    document.addEventListener('keydown', onKey);
    return () => document.removeEventListener('keydown', onKey);
  }, []);

  useEffect(() => {
    let active = true;
    const term = query.trim();
    if (term.length < 2) { setResults([]); return () => { active = false; }; }
    const timer = setTimeout(() => employeeService.list({ q: term, perPage: 5 })
      .then((items) => { if (active) setResults(items.slice(0, 5)); })
      .catch(() => { if (active) setResults([]); }), 250);
    return () => { active = false; clearTimeout(timer); };
  }, [query]);

  const unread = items.filter((n) => !n.read).slice(0, 4);

  return (
    <header className="sticky top-0 z-40 bg-white/85 backdrop-blur-md border-b border-[#ECE9F6]">
      <div className="flex h-16 items-center gap-3 px-4 sm:px-6">
        <button
          onClick={() => setSidebarOpen(true)}
          className="lg:hidden rounded-xl p-2 text-ink-muted hover:bg-brand-pale hover:text-brand transition"
          aria-label="Open navigation"
        >
          <Menu size={20} />
        </button>

        <div className="relative flex-1 max-w-md">
          <Search size={17} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-[#A5A2BC]" />
          <input
            ref={searchRef}
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onFocus={() => setFocused(true)}
            onBlur={() => setTimeout(() => setFocused(false), 150)}
            placeholder="Search employees, pages…"
            className="h-10 w-full rounded-xl border border-transparent bg-[#F5F3FB] pl-10 pr-16 text-sm text-ink placeholder:text-[#A5A2BC] transition focus:border-brand/30 focus:bg-white focus:ring-4 focus:ring-brand/10 focus:outline-none"
            aria-label="Global search"
          />
          <span className="pointer-events-none absolute right-2.5 top-1/2 hidden sm:flex -translate-y-1/2 items-center gap-0.5 rounded-md border border-[#E4E0F0] bg-white px-1.5 py-0.5 text-[10px] font-semibold text-[#A5A2BC]">
            <Command size={9} /> K
          </span>
          {focused && results.length > 0 && (
            <div className="absolute left-0 right-0 top-12 z-50 rounded-xl border border-[#ECE9F6] bg-white py-1.5 shadow-pop animate-scale-in">
              <p className="px-3 py-1 text-[10px] font-bold uppercase tracking-wider text-ink-muted">Employees</p>
              {results.map((r) => (
                <button
                  key={r.id}
                  onMouseDown={() => navigate(`/app/employees/${r.id}`)}
                  className="flex w-full items-center gap-2.5 px-3 py-2 text-left hover:bg-brand-pale transition"
                >
                  <Avatar name={r.name} size="xs" />
                  <span className="min-w-0">
                    <span className="block truncate text-[13px] font-medium text-ink">{r.name}</span>
                    <span className="block truncate text-[11px] text-ink-muted">{r.position} · {r.department}</span>
                  </span>
                </button>
              ))}
            </div>
          )}
        </div>

        <div className="ml-auto flex items-center gap-1.5">
          <Dropdown
            width="w-64"
            trigger={
              <button type="button" className="hidden md:flex h-10 items-center gap-2 rounded-xl border border-[#E6E2F3] px-3 text-[12.5px] font-semibold text-ink hover:border-brand/40 transition">
                <Building2 size={14} className="text-brand" />
                <span className="max-w-[120px] truncate">{org.name}</span>
              </button>
            }
            items={[{ label: 'Manage organisation', onClick: () => navigate('/app/settings') }]}
          />

          <Dropdown
            width="w-80"
            trigger={
              <span className="relative grid h-10 w-10 place-items-center rounded-xl text-ink-muted hover:bg-brand-pale hover:text-brand transition">
                <Bell size={18} />
                {unreadCount > 0 && (
                  <span className="absolute right-2 top-2 grid h-4 min-w-4 place-items-center rounded-full bg-danger px-1 text-[9.5px] font-bold text-white ring-2 ring-white">
                    {unreadCount}
                  </span>
                )}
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
                  <span className="block max-w-[110px] truncate text-[12.5px] font-semibold text-ink">{user?.name}</span>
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
      </div>
    </header>
  );
}
