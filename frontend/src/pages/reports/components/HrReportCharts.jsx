import { Download } from 'lucide-react';
import ChartCard from '../../../components/charts/ChartCard';
import { TrendArea, GroupedBar, Donut, Bars } from '../../../components/charts';
import Button from '../../../components/common/Button';
import { currency } from '../../../utils/format';
import { exportAttendance, exportLeave, exportPayroll, exportWorkforce } from '../reportExports';
import { LEAVE_KEYS, PAY_KEYS } from '../chartKeys';

const ExportButton = ({ onClick }) => (
  <Button size="sm" variant="ghost" icon={Download} onClick={onClick}>Export</Button>
);

/** The six HR report charts, each with an export of its underlying rows. */
export default function HrReportCharts({ view, runs, period, department }) {
  return (
    <div className="mt-5 grid gap-5 lg:grid-cols-2">
      <ChartCard title="Employee growth" subtitle={`${period}: workforce headcount over time`}
        action={<ExportButton onClick={() => exportWorkforce(view.filteredPeople)} />}>
        <TrendArea data={view.selectedGrowth} dataKey="value" xKey="label" name="Employees"
          formatter={(value) => `${value} employees`} height={250} />
      </ChartCard>
      <ChartCard title="Attendance rate" subtitle="Monthly attendance trend"
        action={<ExportButton onClick={() => exportAttendance(view.filteredAttendance)} />}>
        <TrendArea data={view.selectedAttendanceTrend} dataKey="value" name="Attendance rate"
          formatter={(value) => `${value}%`} height={250} />
      </ChartCard>
      <ChartCard title="Payroll" subtitle="Gross and net payroll by month"
        action={<ExportButton onClick={() => exportPayroll(runs)} />}>
        <GroupedBar data={view.payrollTrend} keys={PAY_KEYS} formatter={(value) => currency(value)}
          height={260} />
      </ChartCard>
      <ChartCard title="Leave usage" subtitle="Monthly requests by status"
        action={<ExportButton onClick={() => exportLeave(view.filteredLeave)} />}>
        <GroupedBar data={view.selectedLeaveTrend} keys={LEAVE_KEYS} height={260} />
      </ChartCard>
      <ChartCard title="Department headcount"
        subtitle={department === 'All' ? 'Employees by department' : `${department} workforce mix`}>
        <Donut data={view.filteredHeadcount} height={250} formatter={(value) => `${value} employees`} />
      </ChartCard>
      <ChartCard title="Attendance by department" subtitle="Present, late and absent records today">
        <Bars data={view.departmentRates} xKey="label" color="#5B2BEF" horizontal
          formatter={(value) => `${value}%`} height={260} />
      </ChartCard>
    </div>
  );
}
