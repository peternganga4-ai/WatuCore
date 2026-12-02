import { CalendarDays, Clock3 } from 'lucide-react';
import Card from '../../../components/common/Card';
import { StatusBadge } from '../../../components/common/Badge';
import DataTable from '../../../components/tables/DataTable';
import EmptyState from '../../../components/common/EmptyState';
import { dateShort } from '../../../utils/format';

const status = { key: 'status', header: 'Status', render: (r) => <StatusBadge status={r.status} /> };

/** This employee's attendance records. */
export function AttendanceHistory({ records }) {
  return (
    <Card
      padded={false}
      header={{ title: 'Attendance history', subtitle: `${records.length} records on file` }}
    >
      {records.length ? (
        <DataTable
          pageSize={6}
          rowKey={(r) => r.id}
          rows={records}
          columns={[
            { key: 'date', header: 'Date', render: (r) => dateShort(r.date) },
            { key: 'checkIn', header: 'Check in' },
            { key: 'checkOut', header: 'Check out' },
            { key: 'hours', header: 'Hours', render: (r) => `${r.hours}h` },
            status,
          ]}
        />
      ) : (
        <div className="p-5">
          <EmptyState icon={Clock3} title="No attendance records"
            description="Attendance will appear here once this employee clocks in." />
        </div>
      )}
    </Card>
  );
}

/** This employee's leave requests. */
export function LeaveHistory({ requests }) {
  return (
    <Card padded={false} header={{ title: 'Leave history', subtitle: `${requests.length} requests` }}>
      {requests.length ? (
        <DataTable
          pageSize={6}
          rowKey={(r) => r.id}
          rows={requests}
          columns={[
            { key: 'type', header: 'Type' },
            { key: 'startDate', header: 'From', render: (r) => dateShort(r.startDate) },
            { key: 'endDate', header: 'To', render: (r) => dateShort(r.endDate) },
            { key: 'days', header: 'Days' },
            status,
          ]}
        />
      ) : (
        <div className="p-5">
          <EmptyState icon={CalendarDays} title="No leave requests"
            description="Approved and pending leave will be listed here." />
        </div>
      )}
    </Card>
  );
}
