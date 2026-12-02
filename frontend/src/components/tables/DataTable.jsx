import { useMemo, useState } from 'react';
import EmptyState from '../common/EmptyState';
import { sortRows } from './dataTable/sortRows';
import TableHead from './dataTable/TableHead';
import TableRow from './dataTable/TableRow';
import Pagination from './dataTable/Pagination';

/**
 * Client-side sortable, paginated table over rows already loaded from the API.
 * Columns: { key, header, sortable, sortValue, render, align, className, headerClass }.
 */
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

  const sorted = useMemo(() => sortRows(rows, columns, sort), [rows, sort, columns]);

  const totalPages = Math.max(1, Math.ceil(sorted.length / pageSize));
  const current = Math.min(page, totalPages);
  const paged = sorted.slice((current - 1) * pageSize, current * pageSize);
  const allSelected = paged.length > 0 && paged.every((r) => selected.includes(rowKey(r)));

  const toggleSort = (key) =>
    setSort((s) => ({ key, dir: s.key === key && s.dir === 'asc' ? 'desc' : 'asc' }));

  const selectAll = (checked) => {
    const ids = paged.map(rowKey);
    onSelect?.(
      checked
        ? Array.from(new Set([...selected, ...ids]))
        : selected.filter((id) => !ids.includes(id))
    );
  };

  if (!rows.length) {
    return (
      <EmptyState title={emptyTitle} description={emptyDescription}
        actionLabel={emptyAction?.label} onAction={emptyAction?.onClick} />
    );
  }

  return (
    <div>
      <div className="table-scroll">
        <table className="min-w-full">
          <TableHead columns={columns} sort={sort} onSort={toggleSort} selectable={selectable}
            allSelected={allSelected} onSelectAll={selectAll} />
          <tbody>
            {paged.map((row) => {
              const id = rowKey(row);
              return (
                <TableRow key={id} row={row} id={id} columns={columns} dense={dense} onRowClick={onRowClick}
                  selectable={selectable} selected={selected} onSelect={onSelect} />
              );
            })}
          </tbody>
        </table>
      </div>

      <Pagination current={current} totalPages={totalPages} pageSize={pageSize} total={sorted.length}
        setPage={setPage} />
    </div>
  );
}
