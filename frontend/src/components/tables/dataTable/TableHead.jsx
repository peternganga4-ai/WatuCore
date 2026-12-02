import { ArrowUpDown, ArrowUp, ArrowDown } from 'lucide-react';
import cn from '../../../utils/cn';

const CHECKBOX = 'h-4 w-4 rounded border-[#CFC9E6] accent-brand cursor-pointer';
const SORT_BUTTON = 'inline-flex items-center gap-1.5 hover:text-brand transition uppercase tracking-wider';

/** Header row: optional select-all box and sortable column headers. */
export default function TableHead({ columns, sort, onSort, selectable, allSelected, onSelectAll }) {
  return (
    <thead>
      <tr className="border-b border-[#F0EDF8] bg-[#FBFAFE]">
        {selectable && (
          <th className="w-10 pl-4">
            <input
              type="checkbox"
              aria-label="Select all rows"
              checked={allSelected}
              onChange={(e) => onSelectAll(e.target.checked)}
              className={CHECKBOX}
            />
          </th>
        )}
        {columns.map((col) => (
          <th key={col.key} className={cn('th', col.align === 'right' && 'text-right', col.headerClass)}>
            {col.sortable ? (
              <button onClick={() => onSort(col.key)} className={SORT_BUTTON}>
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
  );
}
