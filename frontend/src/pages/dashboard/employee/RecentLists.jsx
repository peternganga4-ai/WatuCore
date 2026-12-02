import { Link } from 'react-router-dom';
import { ArrowRight } from 'lucide-react';
import Card from '../../../components/common/Card';
import Button from '../../../components/common/Button';
import { StatusBadge } from '../../../components/common/Badge';
import { dateShort } from '../../../utils/format';

const ROW = 'flex items-center justify-between gap-3 py-3 first:pt-0 last:pb-0';
const viewAll = (to, label) => (
  <Button size="sm" variant="ghost" as={Link} to={to} iconRight={ArrowRight}>{label}</Button>
);

/** The employee's latest attendance days and leave requests. */
export default function RecentLists({ attendance, leave }) {
  return (
    <div className="mt-5 grid gap-5 lg:grid-cols-2">
      <Card header={{ title: 'Attendance', subtitle: 'Your latest recorded work days',
        action: viewAll('/app/attendance', 'View all') }}>
        {attendance.length ? (
          <ul className="divide-y divide-[#F0EDF8]">
            {attendance.map((record) => (
              <li key={record.id} className={ROW}>
                <div>
                  <p className="text-[13px] font-semibold text-ink">{dateShort(record.date)}</p>
                  <p className="mt-0.5 text-[11.5px] text-ink-muted">
                    {record.checkIn || 'No clock-in'}{record.checkOut ? ` – ${record.checkOut}` : ''}
                  </p>
                </div>
                <StatusBadge status={record.status} />
              </li>
            ))}
          </ul>
        ) : <p className="text-[13px] text-ink-muted">No attendance records yet.</p>}
      </Card>

      <Card header={{ title: 'Leave requests', subtitle: 'Your recent requests',
        action: viewAll('/app/leave', 'Manage leave') }}>
        {leave.length ? (
          <ul className="divide-y divide-[#F0EDF8]">
            {leave.map((request) => (
              <li key={request.id} className={ROW}>
                <div>
                  <p className="text-[13px] font-semibold text-ink">{request.type} leave</p>
                  <p className="mt-0.5 text-[11.5px] text-ink-muted">
                    {dateShort(request.start)} · {request.days} {request.days === 1 ? 'day' : 'days'}
                  </p>
                </div>
                <StatusBadge status={request.status} />
              </li>
            ))}
          </ul>
        ) : <p className="text-[13px] text-ink-muted">You have no leave requests.</p>}
      </Card>
    </div>
  );
}
