import { Link } from 'react-router-dom';
import { LogOut, Sparkles } from 'lucide-react';
import Avatar from '../../common/Avatar';
import { ROLE_LABELS } from '../../../utils/permissions';

const ROLE_CARD = 'mb-2 rounded-xl border border-brand-light/20 bg-gradient-to-br from-brand/40 '
  + 'to-brand-light/10 p-3';

/** Role reminder and the signed-in user with a sign-out button. */
export default function SidebarFooter({ user, role, logout, close }) {
  return (
    <div className="px-3 pb-3">
      <div className={ROLE_CARD}>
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
  );
}
