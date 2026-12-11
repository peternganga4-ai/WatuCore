import Badge from '../../../components/common/Badge';
import TableHead from '../../../components/tables/dataTable/TableHead';
import TableRow from '../../../components/tables/dataTable/TableRow';
import Pagination from '../../../components/tables/dataTable/Pagination';
import { dateShort, time } from '../../../utils/format';
import { ROLE_LABELS } from '../../../utils/permissions';

const STATUS_TONES = { success: 'success', failure: 'danger', security: 'warning' };
const NO_SORT = { key: null, dir: 'asc' };
const muted = (text) => <span className="text-ink-muted">{text || '—'}</span>;

// No column is sortable: the API returns newest first, and sorting one page would mislead.
const COLUMNS = [
  { key: 'time', header: 'Time', className: 'whitespace-nowrap', render: (r) => (
    <><span className="block text-ink">{dateShort(r.time)}</span>{muted(time(r.time))}</>
  ) },
  { key: 'actor', header: 'Actor', render: (r) => r.actor || 'System' },
  { key: 'role', header: 'Role', render: (r) => muted(ROLE_LABELS[r.role] || r.role) },
  { key: 'action', header: 'Action', render: (r) => (
    <code className="text-[12px] text-ink">{r.action}</code>
  ) },
  { key: 'resource', header: 'Resource', render: (r) => muted(
    r.resource ? r.resource + (r.resourceId ? ` #${r.resourceId}` : '') : '',
  ) },
  { key: 'summary', header: 'Summary', className: 'min-w-[16rem]', render: (r) => r.summary || '—' },
  { key: 'status', header: 'Status', render: (r) => (
    <Badge tone={STATUS_TONES[r.status] || 'neutral'} dot>{r.status || 'unknown'}</Badge>
  ) },
];

/** One server page of audit entries, with the API's own page counts. */
export default function AuditLogTable({ items, pagination, setPage }) {
  return (
    <div>
      <div className="table-scroll">
        <table className="min-w-full">
          <TableHead columns={COLUMNS} sort={NO_SORT} onSort={() => {}} />
          <tbody>
            {items.map((row) => (
              <TableRow key={row.id} row={row} id={row.id} columns={COLUMNS} selected={[]} />
            ))}
          </tbody>
        </table>
      </div>
      <Pagination current={pagination.page} totalPages={pagination.pages}
        pageSize={pagination.perPage} total={pagination.total} setPage={setPage} />
    </div>
  );
}
