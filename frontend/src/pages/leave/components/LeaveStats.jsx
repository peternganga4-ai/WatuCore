import { X, CalendarDays, Clock3, CheckCircle2 } from 'lucide-react';
import StatCard from '../../../components/common/StatCard';

/** Request counts by status and approved days, from the loaded requests. */
export default function LeaveStats({ stats }) {
  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
      <StatCard label="Pending approval" value={stats.pending} hint="Waiting on a manager"
        icon={Clock3} tone="warning" />
      <StatCard label="Approved this cycle" value={stats.approved} hint="Requests cleared"
        icon={CheckCircle2} tone="success" />
      <StatCard label="Rejected" value={stats.rejected} hint="Declined requests" icon={X} tone="danger" />
      <StatCard label="Days taken" value={stats.days} hint="Approved leave days"
        icon={CalendarDays} tone="brand" />
    </div>
  );
}
