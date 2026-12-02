import cn from '../../../utils/cn';

const CHECKBOX = 'h-4 w-4 rounded border-[#CFC9E6] accent-brand cursor-pointer';

/** One body row; the selection cell stops clicks reaching the row's own handler. */
export default function TableRow({ row, id, columns, dense, onRowClick, selectable, selected, onSelect }) {
  return (
    <tr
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
            className={CHECKBOX}
          />
        </td>
      )}
      {columns.map((col) => (
        <td
          key={col.key}
          className={cn(
            dense ? 'px-4 py-2.5 text-sm' : 'td',
            col.align === 'right' && 'text-right',
            col.className,
          )}
        >
          {col.render ? col.render(row) : row[col.key]}
        </td>
      ))}
    </tr>
  );
}
