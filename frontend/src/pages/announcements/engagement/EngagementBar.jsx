import { useState } from 'react';
import { BarChart3, CheckCheck, MessageSquare } from 'lucide-react';
import Button from '../../../components/common/Button';
import cn from '../../../utils/cn';
import { REACTIONS } from './reactionTypes';
import { useEngagement } from './useEngagement';
import ReactorsModal from './ReactorsModal';

const CHIP = 'inline-flex items-center overflow-hidden rounded-full border text-[11.5px] transition';
const PART = 'inline-flex items-center px-2 py-1 focus:outline-none focus-visible:ring-2 '
  + 'focus-visible:ring-inset focus-visible:ring-brand';

/**
 * Reactions, discussion and acknowledgement controls under one announcement.
 * Each reaction chip has two buttons: the icon adds or removes your reaction, and
 * the count opens the list of who reacted (still readable when reactions are off).
 */
export default function EngagementBar({ item, toast, onDiscuss, onStats }) {
  const { reactions, receipt, busy, version, react, acknowledge, syncCounts } =
    useEngagement(item, toast);
  const [listTab, setListTab] = useState(null); // null = popup closed
  const open = item.interactionsEnabled !== false;
  const acknowledged = !!receipt?.acknowledgedAt;
  return (
    <div className="mt-3 flex flex-wrap items-center gap-2 border-t border-[#F0EDF8] pt-3">
      {REACTIONS.map(({ name, Icon, label }) => {
        const mine = reactions?.mine === name;
        const count = reactions?.counts?.[name] ?? 0;
        return (
          <span key={name} className={cn(CHIP, mine
            ? 'border-brand bg-brand-pale text-brand' : 'border-[#ECE9F6] text-ink-muted')}>
            <button type="button" title={mine ? `Remove ${label}` : label}
              aria-label={mine ? `Remove your ${label} reaction` : `React with ${label}`}
              aria-pressed={mine} disabled={!open || busy} onClick={() => react(name)}
              className={cn(PART, 'pr-1', !open && 'cursor-not-allowed opacity-60')}>
              <Icon size={13} />
            </button>
            <button type="button" disabled={count === 0} onClick={() => setListTab(name)}
              aria-label={`See who reacted with ${label} (${count})`}
              className={cn(PART, 'pl-1 font-semibold', count > 0 && 'hover:underline',
                count === 0 && 'cursor-default')}>
              {count}
            </button>
          </span>
        );
      })}
      <Button size="sm" variant="ghost" icon={MessageSquare} onClick={onDiscuss}>Discussion</Button>
      {onStats && <Button size="sm" variant="ghost" icon={BarChart3} onClick={onStats}>Engagement</Button>}
      {item.requiresAcknowledgement && (
        <Button size="sm" className="ml-auto" icon={CheckCheck} variant={acknowledged ? 'outline' : 'primary'}
          disabled={acknowledged || busy} onClick={acknowledge}>
          {acknowledged ? 'Acknowledged' : 'Acknowledge'}
        </Button>
      )}
      {!open && <p className="w-full text-[11px] text-ink-muted">Comments and reactions are off.</p>}
      <ReactorsModal item={item} open={listTab !== null} initialTab={listTab} version={version}
        onClose={() => setListTab(null)} onCounts={syncCounts} />
    </div>
  );
}
