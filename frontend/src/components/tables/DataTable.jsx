import { useMemo, useState } from 'react';
import { ArrowUpDown, ArrowUp, ArrowDown, ChevronLeft, ChevronRight } from 'lucide-react';
import cn from '../../utils/cn';
import EmptyState from '../common/EmptyState';

export default function DataTable({
  columns,
  rows,
  pageSize = 8,
  selectable = false,
  selected = [],
  onSelect,
  emptyTitle = 'No records found',
  emptyDescription = 'Try adjusting your search or filters.',
  emptyAction,
  rowKey = (r) => r.id,
  onRowClick,
  dense = false,
}) {
  const [sort, setSort] = useState({ key: null, dir: 'asc' });
  const [page, setPage] = useState(1);

  const sorted = useMemo(() => {
    if (!sort.key) return rows;
    const col = columns.find((c) => c.key === sort.key);
    const get = col?.sortValue || ((r) => r[sort.key]);
    return [...rows].sort((a, b) => {
      const av = get(a);
      const bv = get(b);
      if (av == null) return 1;
      if (bv == null) return -1;
      if (typeof av === 'number' && typeof bv === 'number') return sort.dir === 'asc' ? av - bv : bv - av;
      return sort.dir === 'asc'
        ? String(av).localeCompare(String(bv))
        : String(bv).localeCompare(String(av));
    });
  }, [rows, sort, columns]);

  const totalPages = Math.max(1, Math.ceil(sorted.length / pageSize));
  const current = Math.min(page, totalPages);
  const paged = sorted.slice((current - 1) * pageSize, current * pageSize);
  const allSelected = paged.length > 0 && paged.every((r) => selected.includes(rowKey(r)));

  const toggleSort = (key) =>
    setSort((s) => ({ key, dir: s.key === key && s.dir === 'asc' ? 'desc' : 'asc' }));

  if (!rows.length) {
    return <EmptyState title={emptyTitle} description={emptyDescription} actionLabel={emptyAction?.label} onAction={emptyAction?.onClick} />;
  }

  return (
    <div>
      <div className="table-scroll">
        <table className="min-w-full">
          <thead>
            <tr className="border-b border-[#F0EDF8] bg-[#FBFAFE]">
              {selectable && (
                <th className="w-10 pl-4">
                  <input
                    type="checkbox"
                    aria-label="Select all rows"
                    checked={allSelected}
                    onChange={(e) => {
                      const ids = paged.map(rowKey);
                      onSelect?.(
                        e.target.checked
                          ? Array.from(new Set([...selected, ...ids]))
                          : selected.filter((id) => !ids.includes(id))
                      );
                    }}
                    className="h-4 w-4 rounded border-[#CFC9E6] accent-brand cursor-pointer"
                  />
                </th>
              )}
              {columns.map((col) => (
                <th key={col.key} className={cn('th', col.align === 'right' && 'text-right', col.headerClass)}>
                  {col.sortable ? (
                    <button
                      onClick={() => toggleSort(col.key)}
                      className="inline-flex items-center gap-1.5 hover:text-brand transition uppercase tracking-wider"
                    >
                      {col.header}
                      {sort.key === col.key ? (
                        sort.dir === 'asc' ? <ArrowUp size={12} /> : <ArrowDown size={12} />
                      ) : (
                        <ArrowUpDown size={12} className="opacity-40" />
                      )}
                    </button>
                  ) : (
                    col.header
                  )}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {paged.map((row) => {
              const id = rowKey(row);
              return (
                <tr
                  key={id}
                  onClick={onRowClick ? () => onRowClick(row) : undefined}
                  className={cn(
                    'border-b border-[#F5F3FB] last:border-0 transition-colors',
                    onRowClick && 'cursor-pointer',
                    'hover:bg-[#FBFAFE]'
                  )}
                >
                  {selectable && (
                    <td className="pl-4" onClick={(e) => e.stopPropagation()}>
                      <input
                        type="checkbox"
                        aria-label={`Select row ${id}`}
                        checked={selected.includes(id)}
                        onChange={(e) =>
                          onSelect?.(
                            e.target.checked ? [...selected, id] : selected.filter((s) => s !== id)
                          )
                        }
                        className="h-4 w-4 rounded border-[#CFC9E6] accent-brand cursor-pointer"
                      />
                    </td>
                  )}
                  {columns.map((col) => (
                    <td
                      key={col.key}
                      className={cn(dense ? 'px-4 py-2.5 text-sm' : 'td', col.align === 'right' && 'text-right', col.className)}
                    >
                      {col.render ? col.render(row) : row[col.key]}
                    </td>
                  ))}
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>

      <div className="flex flex-col sm:flex-row items-center justify-between gap-3 px-4 py-3 border-t border-[#F0EDF8]">
        <p className="text-[12.5px] text-ink-muted">
          Showing <span className="font-semibold text-ink">{(current - 1) * pageSize + 1}</span>–
          <span className="font-semibold text-ink">{Math.min(current * pageSize, sorted.length)}</span> of{' '}
          <span className="font-semibold text-ink">{sorted.length}</span>
        </p>
        <div className="flex items-center gap-1">
          <button
            onClick={() => setPage((p) => Math.max(1, p - 1))}
            disabled={current === 1}
            className="p-1.5 rounded-lg border border-[#E6E2F3] text-ink-muted hover:text-brand hover:border-brand/40 disabled:opacity-40 disabled:pointer-events-none transition"
            aria-label="Previous page"
          >
            <ChevronLeft size={15} />
          </button>
          {Array.from({ length: totalPages }).slice(0, 7).map((_, i) => (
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
          {totalPages > 7 && <span className="px-1 text-ink-muted text-xs">…</span>}
          <button
            onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
            disabled={current === totalPages}
            className="p-1.5 rounded-lg border border-[#E6E2F3] text-ink-muted hover:text-brand hover:border-brand/40 disabled:opacity-40 disabled:pointer-events-none transition"
            aria-label="Next page"
          >
            <ChevronRight size={15} />
          </button>
        </div>
      </div>
    </div>
  );
}
