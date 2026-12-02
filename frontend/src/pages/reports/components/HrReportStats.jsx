import { Users, CalendarCheck, Wallet, CalendarDays } from 'lucide-react';
import StatCard from '../../../components/common/StatCard';
import { currency } from '../../../utils/format';

/** Headline figures for the HR report. */
export default function HrReportStats({ summary, view }) {
  const pending = view.filteredLeave.filter((request) => request.status === 'Pending').length;
  return (
    <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
      <StatCard label="Employees" value={view.filteredPeople.length} delta={summary.totalEmployeesChange}
        icon={Users} tone="brand" hint="Current workforce" />
      <StatCard label="Attendance today" value={view.rate} suffix="%" delta={summary.attendanceRateChange}
        icon={CalendarCheck} tone="success"
        hint={`${view.presentCount} of ${view.totalAttendance} recorded`} />
      <StatCard label="Monthly payroll" value={currency(summary.monthlyPayroll)}
        delta={summary.monthlyPayrollChange}
        icon={Wallet} tone="dark" hint={view.latestRun?.period || 'Latest run'} />
      <StatCard label="Leave requests" value={view.filteredLeave.length} icon={CalendarDays} tone="warning"
        hint={`${pending} pending`} />
    </div>
  );
}
