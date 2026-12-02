import { NavLink } from 'react-router-dom';
import cn from '../../../utils/cn';
import Icon from '../Icon';

const LINK = 'group relative flex items-center gap-2.5 rounded-lg px-3 py-2.5 text-[13px] font-medium '
  + 'transition-all duration-200';
const ACTIVE = 'bg-white text-brand-deep shadow-[0_6px_16px_-10px_rgba(0,0,0,.6)]';
const IDLE = 'text-white/70 hover:bg-white/[0.08] hover:text-white';
const BADGE = 'rounded-full bg-brand px-1.5 py-0.5 text-[10px] font-bold leading-none text-white';

/** The role's navigation groups; `badges` maps a badge key to its count. */
export default function SidebarNav({ groups, badges, onNavigate }) {
  return (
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
                    onClick={onNavigate}
                    className={({ isActive }) => cn(LINK, isActive ? ACTIVE : IDLE)}
                  >
                    {({ isActive }) => (
                      <>
                        <Icon name={item.icon} size={17} strokeWidth={2}
                          className={isActive ? 'text-brand' : ''} />
                        <span className="flex-1 truncate">{item.label}</span>
                        {badgeCount > 0 && <span className={BADGE}>{badgeCount}</span>}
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
  );
}
