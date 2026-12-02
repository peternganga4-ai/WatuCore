import { StatusBadge } from '../../../components/common/Badge';
import Avatar from '../../../components/common/Avatar';
import { dateShort } from '../../../utils/format';

/** Columns of the daily attendance table. */
export const recordColumns = [
  {
    key: 'name',
    header: 'Employee',
    sortable: true,
    sortValue: (r) => r.name,
    render: (r) => (
      <div className="flex items-center gap-2.5">
        <Avatar name={r.name} size="xs" />
        <div className="min-w-0">
          <p className="truncate text-[13px] font-semibold text-ink">{r.name}</p>
          <p className="truncate text-[11px] text-ink-muted">{r.employeeId}</p>
        </div>
      </div>
    ),
  },
  { key: 'department', header: 'Department', sortable: true },
  { key: 'date', header: 'Date', render: (r) => dateShort(r.date), sortable: true },
  { key: 'checkIn', header: 'In', render: (r) => <span className="tabular-nums">{r.checkIn}</span> },
  { key: 'checkOut', header: 'Out', render: (r) => <span className="tabular-nums">{r.checkOut}</span> },
  {
    key: 'hours',
    header: 'Hours',
    sortable: true,
    render: (r) => <span className="tabular-nums font-medium">{r.hours}h</span>,
  },
  { key: 'status', header: 'Status', render: (r) => <StatusBadge status={r.status} /> },
];
