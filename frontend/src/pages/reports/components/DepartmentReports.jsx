import { Users, CalendarCheck, CalendarDays } from 'lucide-react';
import PageHeader from '../../../components/layout/PageHeader';
import StatCard from '../../../components/common/StatCard';
import ChartCard from '../../../components/charts/ChartCard';
import { TrendArea, GroupedBar, Donut } from '../../../components/charts';
import { LEAVE_KEYS } from '../chartKeys';

/** Reports for department managers: their department only (scoped by the API). */
export default function DepartmentReports({ data }) {
  const { headcount, attendance, leave, people, growth, attendanceTrend, leaveTrend } = data;
  const present = attendance.summary.present || 0;
  const expected = attendance.summary.expected || 0;
  // Display percentage of today's server counts.
  const attendanceRate = expected ? Math.round((present / expected) * 100) : 0;
  const pendingLeave = leave.filter((request) => request.status === 'Pending').length;
  return (
    <div>
      <PageHeader title="Department reports"
        description="Attendance, leave and workforce information for your assigned department." />
      <div className="grid gap-4 sm:grid-cols-3">
        <StatCard label="Employees" value={people.length} icon={Users} tone="brand"
          hint="Assigned department" />
        <StatCard label="Attendance today" value={attendanceRate} suffix="%" icon={CalendarCheck}
          tone="success"
          hint={present + ' of ' + expected + ' recorded'} />
        <StatCard label="Leave requests" value={leave.length} icon={CalendarDays} tone="warning"
          hint={pendingLeave + ' pending'} />
      </div>
      <div className="mt-5 grid gap-5 lg:grid-cols-2">
        <ChartCard title="Employee growth" subtitle="Department headcount over time">
          <TrendArea data={growth} dataKey="value" xKey="label" name="Employees"
            formatter={(value) => value + ' employees'} height={250} />
        </ChartCard>
        <ChartCard title="Attendance rate" subtitle="Department attendance trend">
          <TrendArea data={attendanceTrend} dataKey="value" name="Attendance rate"
            formatter={(value) => value + '%'} height={250} />
        </ChartCard>
        <ChartCard title="Leave usage" subtitle="Monthly requests by status">
          <GroupedBar data={leaveTrend} keys={LEAVE_KEYS} height={250} />
        </ChartCard>
        <ChartCard title="Employees by department" subtitle="Only records visible in your assigned scope">
          <Donut data={headcount} height={250} formatter={(value) => value + ' employees'} />
        </ChartCard>
      </div>
    </div>
  );
}
