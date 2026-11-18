import {
  CalendarOff, Wallet, Target, Megaphone, Settings2, BellDot, MoreVertical, Trash2,
} from 'lucide-react';
import cn from '../../utils/cn';
import { relative } from '../../utils/format';
import Dropdown from './Dropdown';

const ICONS = {
  Leave: { icon: CalendarOff, tone: 'bg-warning/10 text-[#B45309]' },
  Payroll: { icon: Wallet, tone: 'bg-success/10 text-success' },
  Performance: { icon: Target, tone: 'bg-brand-pale text-brand' },
  Announcements: { icon: Megaphone, tone: 'bg-info/10 text-info' },
  System: { icon: Settings2, tone: 'bg-[#F1EFF8] text-ink-muted' },
  Attendance: { icon: BellDot, tone: 'bg-brand-pale text-brand-deep' },
  Other: { icon: BellDot, tone: 'bg-[#F1EFF8] text-ink-muted' },
};

export default function NotificationItem({ item, onOpen, onMarkRead, onDelete, compact = false }) {
  const meta = ICONS[item.category] || ICONS.Other;
  const Icon = meta.icon;

  return (
    <div
      className={cn(
        'group relative flex gap-3 px-4 py-3.5 transition-colors sm:px-5',
        item.read ? 'bg-white hover:bg-[#FBFAFE]' : 'bg-brand-pale/40 hover:bg-brand-pale/70'
      )}
    >
      <span className={cn('mt-0.5 grid h-9 w-9 shrink-0 place-items-center rounded-xl', meta.tone)}>
        <Icon size={16} />
      </span>

      <button
        type="button"
        onClick={() => onOpen?.(item)}
        className="min-w-0 flex-1 text-left"
      >
        <span className="flex flex-wrap items-center gap-x-2 gap-y-1">
          <span className={cn('text-[13.5px] leading-snug', item.read ? 'font-medium text-ink' : 'font-semibold text-ink')}>
            {item.title}
          </span>
          {item.important && (
            <span className="rounded bg-danger/10 px-1.5 py-0.5 text-[9.5px] font-bold uppercase tracking-wide text-danger">
              Important
            </span>
          )}
          {!item.read && <span className="h-1.5 w-1.5 rounded-full bg-brand" aria-label="Unread" />}
        </span>
        {!compact && <span className="mt-0.5 block text-[12.5px] leading-relaxed text-ink-muted">{item.body}</span>}
        <span className="mt-1 block text-[11px] text-[#A5A2BC]">
          {item.category} · {relative(item.time)}
        </span>
      </button>

      <Dropdown
        width="w-44"
        trigger={
          <span className="grid h-8 w-8 place-items-center rounded-lg text-[#A5A2BC] opacity-0 transition group-hover:opacity-100 hover:bg-white hover:text-ink">
            <MoreVertical size={15} />
          </span>
        }
        items={[
          { label: item.read ? 'Already read' : 'Mark as read', disabled: item.read, onClick: () => onMarkRead?.(item.id) },
          { label: 'Open', onClick: () => onOpen?.(item) },
          { divider: true },
          { label: 'Delete', icon: Trash2, danger: true, onClick: () => onDelete?.(item.id) },
        ]}
      />
    </div>
  );
}
