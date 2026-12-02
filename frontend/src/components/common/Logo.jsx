import { Link } from 'react-router-dom';
import cn from '../../utils/cn';

// Single source of the Watucore mark (also the favicon). Served from /public so
// the same file can later be linked from emails and documents.
const ICON_SRC = '/brand/watucore-icon.svg';

/**
 * Watucore brand mark with an optional wordmark.
 * In the app shell `orgName` shows the tenant's name beside the Watucore icon.
 * `compact` shows the icon only; the link then carries the accessible name.
 */
export default function Logo({ to = '/', size = 'md', inverted = false, compact = false, orgName }) {
  const dims = { sm: 28, md: 34, lg: 40 };
  const s = dims[size];
  return (
    <Link
      to={to}
      className="inline-flex items-center gap-2.5 group shrink-0"
      aria-label={compact ? `${orgName || 'Watucore'} home` : undefined}
    >
      <span
        className={cn(
          'block overflow-hidden rounded-xl transition-transform group-hover:scale-105',
          'shadow-[0_8px_20px_-10px_rgba(91,43,239,.95)]',
        )}
        style={{ height: s, width: s }}
      >
        <img src={ICON_SRC} alt="" width={s} height={s} className="block h-full w-full" draggable={false} />
      </span>
      {!compact && (
        <span className={cn('leading-none', inverted ? 'text-white' : 'text-brand-deep')}>
          <span className="block text-[15px] font-extrabold tracking-tight">
            {orgName || 'Watucore'}
          </span>
          <span
            className={cn(
              'block text-[9.5px] font-semibold uppercase tracking-[0.18em] mt-1',
              inverted ? 'text-white/55' : 'text-ink-muted',
            )}
          >
            {orgName ? 'HR Workspace' : 'HRMS Platform'}
          </span>
        </span>
      )}
    </Link>
  );
}
