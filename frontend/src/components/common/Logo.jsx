import { Link } from 'react-router-dom';
import cn from '../../utils/cn';

export default function Logo({ to = '/', size = 'md', inverted = false, compact = false, orgName }) {
  const dims = { sm: 28, md: 34, lg: 40 };
  const s = dims[size];
  return (
    <Link to={to} className="inline-flex items-center gap-2.5 group shrink-0">
      <span
        className="grid place-items-center rounded-xl bg-brand text-white shadow-[0_8px_20px_-10px_rgba(91,43,239,.95)] transition-transform group-hover:scale-105"
        style={{ height: s, width: s }}
      >
        <svg width={s * 0.52} height={s * 0.52} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.6" strokeLinecap="round" strokeLinejoin="round">
          <path d="M6 20V4M18 20V4M6 12h12" />
        </svg>
      </span>
      {!compact && (
        <span className={cn('leading-none', inverted ? 'text-white' : 'text-brand-deep')}>
          <span className="block text-[15px] font-extrabold tracking-tight">
            {orgName || 'PeopleCore'}
          </span>
          <span className={cn('block text-[9.5px] font-semibold uppercase tracking-[0.18em] mt-1', inverted ? 'text-white/55' : 'text-ink-muted')}>
            {orgName ? 'HR Workspace' : 'HRMS Platform'}
          </span>
        </span>
      )}
    </Link>
  );
}
