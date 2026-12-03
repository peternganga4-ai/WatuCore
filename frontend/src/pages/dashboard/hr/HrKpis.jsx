import { Users, CalendarCheck, CalendarOff, Wallet } from 'lucide-react';
import StatCard from '../../../components/common/StatCard';
import { currency } from '../../../utils/format';

/** Headline figures from the server summary; attendance only for permitted roles. */
export default function HrKpis({ stats, canViewAttendance }) {
  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
      <StatCard label="Total employees" value={stats.totalEmployees} delta={stats.totalEmployeesChange}
        icon={Users} tone="brand" />
      {canViewAttendance && (
        <StatCard label="Attendance rate" value={stats.attendanceRate} suffix="%"
          delta={stats.attendanceRateChange} icon={CalendarCheck} tone="success" />
      )}
      <StatCard label="Pending leave requests" value={stats.pendingLeave} delta={stats.pendingLeaveChange}
        invertDelta icon={CalendarOff} tone="warning" />
      {stats.monthlyPayroll != null && (
        <StatCard label="Monthly payroll" value={currency(stats.monthlyPayroll)}
          delta={stats.monthlyPayrollChange} icon={Wallet} tone="dark" />
      )}
    </div>
  );
}
