import { Users, UserCheck, UserX, Clock3 } from 'lucide-react';
import StatCard from '../../../components/common/StatCard';

/** Directory counts by employment status. */
export default function DirectoryStats({ stats }) {
  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
      <StatCard label="Total employees" value={stats.total} hint="With an employee record"
        icon={Users} tone="brand" />
      <StatCard label="Active" value={stats.active} hint="Currently working"
        icon={UserCheck} tone="success" />
      <StatCard label="On probation" value={stats.probation} hint="Probation period"
        icon={Clock3} tone="warning" />
      <StatCard label="Inactive" value={stats.inactive} hint="Deactivated or suspended"
        icon={UserX} tone="danger" />
    </div>
  );
}
