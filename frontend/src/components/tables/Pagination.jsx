import { ChevronLeft, ChevronRight } from 'lucide-react';
import cn from '../../utils/cn';

export default function Pagination({ page, totalPages, onPageChange, className }) {
  if (totalPages <= 1) return null;
  const pages = Array.from({ length: totalPages }, (_, i) => i + 1);
  return (
    <div className={cn('flex items-center gap-1', className)}>
      <button
        onClick={() => onPageChange(Math.max(1, page - 1))}
        disabled={page === 1}
        className="p-1.5 rounded-lg border border-[#E6E2F3] text-ink-muted hover:text-brand disabled:opacity-40 disabled:pointer-events-none transition"
        aria-label="Previous page"
      >
        <ChevronLeft size={15} />
      </button>
      {pages.map((p) => (
        <button
          key={p}
          onClick={() => onPageChange(p)}
          className={cn(
            'h-8 min-w-8 rounded-lg px-2 text-[12.5px] font-semibold transition',
            p === page ? 'bg-brand text-white' : 'text-ink-muted hover:bg-brand-pale'
          )}
        >
          {p}
        </button>
      ))}
      <button
        onClick={() => onPageChange(Math.min(totalPages, page + 1))}
        disabled={page === totalPages}
        className="p-1.5 rounded-lg border border-[#E6E2F3] text-ink-muted hover:text-brand disabled:opacity-40 disabled:pointer-events-none transition"
        aria-label="Next page"
      >
        <ChevronRight size={15} />
      </button>
    </div>
  );
}
