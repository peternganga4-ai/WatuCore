import { StatusBadge } from '../../../components/common/Badge';
import Avatar from '../../../components/common/Avatar';
import { dateShort } from '../../../utils/format';
import Button from '../../../components/common/Button';
import DecisionButtons from './DecisionButtons';
import { today } from '../leaveDates';

/** Usability only: the API re-checks ownership and the "not yet started" rule. */
const cancellable = (r, employeeRef) => r.employeeRef === employeeRef
  && (r.status === 'Pending' || (r.status === 'Approved' && r.start > today()));

function RowActions({ r, canApprove, onDecide, employeeRef, onCancel }) {
  if (cancellable(r, employeeRef)) {
    return <Button size="sm" variant="ghost" onClick={() => onCancel(r)}>Cancel</Button>;
  }
  if (canApprove && r.status === 'Pending') return <DecisionButtons request={r} onDecide={onDecide} />;
  return <span className="text-[11.5px] text-ink-muted">{r.approver}</span>;
}

/**
 * Columns of the leave request table. Decision buttons are a convenience for
 * approver roles; the API decides whether the caller may approve a request.
 */
export function requestColumns({ types, canApprove, onDecide, employeeRef, onCancel }) {
  return [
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
            <p className="truncate text-[11px] text-ink-muted">{r.department}</p>
          </div>
        </div>
      ),
    },
    { key: 'type', header: 'Type', sortable: true, render: (r) => {
      const meta = types.find((t) => t.name === r.type);
      return (
        <span className="inline-flex items-center gap-1.5 text-[12.5px]">
          <span className="h-2 w-2 rounded-full" style={{ background: meta?.color || '#B4B1C9' }} />
          {r.type}
        </span>
      );
    } },
    {
      key: 'start',
      header: 'Period',
      sortable: true,
      render: (r) => (
        <span className="whitespace-nowrap text-[12.5px]">
          {dateShort(r.start)} <span className="text-ink-muted">→</span> {dateShort(r.end)}
        </span>
      ),
    },
    {
      key: 'days',
      header: 'Days',
      sortable: true,
      render: (r) => <span className="font-semibold">{r.days}</span>,
    },
    {
      key: 'reason',
      header: 'Reason',
      className: 'max-w-[200px]',
      render: (r) => <span className="line-clamp-1 text-[12.5px] text-ink-muted">{r.reason}</span>,
    },
    { key: 'status', header: 'Status', render: (r) => <StatusBadge status={r.status} /> },
    {
      key: 'actions',
      header: '',
      align: 'right',
      render: (r) => (
        <RowActions r={r} canApprove={canApprove} onDecide={onDecide} employeeRef={employeeRef}
          onCancel={onCancel} />
      ),
    },
  ];
}
