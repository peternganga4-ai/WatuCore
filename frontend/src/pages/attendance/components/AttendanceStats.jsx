import { Clock3, UserCheck, UserX, Timer } from 'lucide-react';
import StatCard from '../../../components/common/StatCard';

/** Today's attendance summary as computed by the server. */
export default function AttendanceStats({ summary }) {
  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
      <StatCard label="Present today" value={summary.present ?? 0}
        hint={`of ${summary.expected ?? 0} expected`}
        icon={UserCheck} tone="success" />
      <StatCard label="Late arrivals" value={summary.late ?? 0} hint="Clock-in after 08:30"
        icon={Clock3} tone="warning" />
      <StatCard label="Absent" value={summary.absent ?? 0} hint="No check-in recorded"
        icon={UserX} tone="danger" />
      <StatCard label="Average hours" value={`${summary.avgHours ?? 0}h`} hint="Per employee today"
        icon={Timer} tone="brand" />
    </div>
  );
}
