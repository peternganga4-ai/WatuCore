import { ChevronLeft, ChevronRight } from 'lucide-react';
import cn from '../../../utils/cn';

const ARROW = 'p-1.5 rounded-lg border border-[#E6E2F3] text-ink-muted hover:text-brand '
  + 'hover:border-brand/40 disabled:opacity-40 disabled:pointer-events-none transition';
// At most seven page buttons are shown; an ellipsis marks the rest.
const MAX_PAGE_BUTTONS = 7;

/** "Showing x–y of n" with previous/next and page-number buttons. */
export default function Pagination({ current, totalPages, pageSize, total, setPage }) {
  return (
    <div
      className={'flex flex-col sm:flex-row items-center justify-between gap-3 px-4 py-3 '
        + 'border-t border-[#F0EDF8]'}
    >
      <p className="text-[12.5px] text-ink-muted">
        Showing <span className="font-semibold text-ink">{(current - 1) * pageSize + 1}</span>–
        <span className="font-semibold text-ink">{Math.min(current * pageSize, total)}</span> of{' '}
        <span className="font-semibold text-ink">{total}</span>
      </p>
      <div className="flex items-center gap-1">
        <button
          onClick={() => setPage((p) => Math.max(1, p - 1))}
          disabled={current === 1}
          className={ARROW}
          aria-label="Previous page"
        >
          <ChevronLeft size={15} />
        </button>
        {Array.from({ length: totalPages }).slice(0, MAX_PAGE_BUTTONS).map((_, i) => (
          <button
            key={i}
            onClick={() => setPage(i + 1)}
            className={cn(
              'h-8 min-w-8 rounded-lg px-2 text-[12.5px] font-semibold transition',
              current === i + 1
                ? 'bg-brand text-white'
                : 'text-ink-muted hover:bg-brand-pale hover:text-brand-deep'
            )}
          >
            {i + 1}
          </button>
        ))}
        {totalPages > MAX_PAGE_BUTTONS && <span className="px-1 text-ink-muted text-xs">…</span>}
        <button
          onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
          disabled={current === totalPages}
          className={ARROW}
          aria-label="Next page"
        >
          <ChevronRight size={15} />
        </button>
      </div>
    </div>
  );
}
