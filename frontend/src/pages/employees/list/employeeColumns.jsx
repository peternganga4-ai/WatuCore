import { Eye, Pencil, UserMinus, MoreHorizontal } from 'lucide-react';
import Avatar from '../../../components/common/Avatar';
import { StatusBadge } from '../../../components/common/Badge';
import Dropdown from '../../../components/common/Dropdown';
import { dateShort } from '../../../utils/format';

const MENU_TRIGGER = 'grid h-8 w-8 place-items-center rounded-lg text-ink-muted hover:bg-brand-pale '
  + 'hover:text-brand transition';

/** Row actions; edit and deactivate are offered to HR roles and enforced by the API. */
function RowMenu({ row: r, navigate, canManage, onDeactivate }) {
  return (
    <div onClick={(e) => e.stopPropagation()} className="flex justify-end">
      <Dropdown
        trigger={<span className={MENU_TRIGGER}><MoreHorizontal size={16} /></span>}
        items={[
          { label: 'View profile', icon: Eye, onClick: () => navigate(`/app/employees/${r.id}`) },
          canManage && {
            label: 'Edit employee', icon: Pencil, onClick: () => navigate(`/app/employees/${r.id}?edit=1`),
          },
          canManage && { divider: true },
          canManage && {
            label: r.status === 'Deactivated' ? 'Already deactivated' : 'Deactivate',
            icon: UserMinus,
            danger: true,
            disabled: r.status === 'Deactivated',
            onClick: () => onDeactivate(r),
          },
        ].filter(Boolean)}
      />
    </div>
  );
}

/** Columns of the employee directory table. */
export function employeeColumns({ navigate, canManage, onDeactivate }) {
  const muted = (value) => <span className="text-[12.5px] text-ink-muted">{value}</span>;
  return [
    {
      key: 'name',
      header: 'Employee',
      sortable: true,
      sortValue: (r) => r.name,
      render: (r) => (
        <div className="flex items-center gap-3">
          <Avatar name={r.name} size="sm" />
          <div className="min-w-0">
            <p className="truncate text-[13px] font-semibold text-ink">{r.name}</p>
            <p className="truncate text-[11.5px] text-ink-muted">{r.employeeId}</p>
          </div>
        </div>
      ),
    },
    { key: 'email', header: 'Email', sortable: true, render: (r) => muted(r.email) },
    { key: 'department', header: 'Department', sortable: true },
    {
      key: 'position',
      header: 'Position',
      sortable: true,
      render: (r) => <span className="text-[12.5px]">{r.position}</span>,
    },
    { key: 'joiningDate', header: 'Joined', sortable: true, render: (r) => muted(dateShort(r.joiningDate)) },
    { key: 'status', header: 'Status', sortable: true, render: (r) => <StatusBadge status={r.status} /> },
    {
      key: 'actions',
      header: '',
      align: 'right',
      render: (r) => (
        <RowMenu row={r} navigate={navigate} canManage={canManage} onDeactivate={onDeactivate} />
      ),
    },
  ];
}
