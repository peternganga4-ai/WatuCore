import { useState } from 'react';
import Avatar from '../../../components/common/Avatar';
import Badge from '../../../components/common/Badge';
import { exactReactionTime, relativeReactionTime } from '../../../utils/reactionTime';
import { reactionByName } from './reactionTypes';
import { useReactorPhoto } from './useReactorPhoto';

/**
 * One person in the "who reacted" list. The relative time shows the exact date and
 * time on hover (title) and on click or Enter, so it also works on touch screens.
 */
export default function ReactorRow({ person, timeZone, now }) {
  const [exact, setExact] = useState(false);
  const photo = useReactorPhoto(person.photoEmployeeId);
  const reaction = reactionByName(person.reaction);
  const Icon = reaction?.Icon;
  const full = exactReactionTime(person.reactedAt, timeZone);
  return (
    <li className="flex items-center gap-3 py-2.5">
      <span className="relative">
        <Avatar name={person.name} src={photo} size="sm" />
        {Icon && (
          <span className="absolute -bottom-1 -right-1 grid h-5 w-5 place-items-center rounded-full
            border-2 border-white bg-brand-pale text-brand" aria-hidden="true">
            <Icon size={10} />
          </span>
        )}
      </span>
      <div className="min-w-0 flex-1">
        <p className="flex items-center gap-2 truncate text-[13.5px] font-semibold text-ink">
          <span className="truncate">{person.name}</span>
          {person.isMe && <Badge tone="brand">You</Badge>}
        </p>
        <p className="text-[12px] text-ink-muted">{reaction?.label || person.reaction}</p>
      </div>
      <button type="button" onClick={() => setExact((open) => !open)} title={full}
        aria-label={`Reacted ${full}`} aria-pressed={exact}
        className="shrink-0 rounded-md px-1.5 py-0.5 text-right text-[11.5px] text-ink-muted
          hover:bg-brand-pale hover:text-ink focus:outline-none focus-visible:ring-2
          focus-visible:ring-brand">
        <time dateTime={person.reactedAt}>
          {exact ? full : relativeReactionTime(person.reactedAt, timeZone, now)}
        </time>
      </button>
    </li>
  );
}
