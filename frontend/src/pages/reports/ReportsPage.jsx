import { useMemo, useState } from 'react';
import { useAuth } from '../../context/AuthContext';
import { Download, Users, CalendarCheck, Wallet, CalendarDays, Building2, Printer } from 'lucide-react';
import PageHeader from '../../components/layout/PageHeader';
import StatCard from '../../components/common/StatCard';
import ChartCard from '../../components/charts/ChartCard';
import { TrendArea, GroupedBar, Donut, Bars } from '../../components/charts';
import Button from '../../components/common/Button';
import FilterDropdown from '../../components/tables/FilterDropdown';
import { Loader } from '../../components/common/Spinner';
import ErrorState from '../../components/common/ErrorState';
import useAsync from '../../hooks/useAsync';
import { dashboardService } from '../../services/dashboard';
import { attendanceService } from '../../services/attendance';
import { payrollService } from '../../services/payroll';
import { leaveService } from '../../services/leave';
import { employeeService } from '../../services/employees';

import { exportToCsv, printDocument } from '../../utils/export';
import { currency, dateShort } from '../../utils/format';

const PERIODS = ['Last 6 months', 'This year'];

export default function ReportsPage() {
  const [period, setPeriod] = useState('Last 6 months');
  const [department, setDepartment] = useState('All');
  const { role } = useAuth();
  const { data, loading, error, reload } = useAsync(async () => {
    if (role === 'payroll_officer') {
      const [runs, payroll] = await Promise.all([payrollService.runs(), payrollService.trend()]);
      return { mode: 'payroll', runs, payroll };
    }
    const [summary, headcount, attendance, leave, people, growth, attendanceTrend, leaveTrend] = await Promise.all([
      dashboardService.hrSummary(),
      dashboardService.headcount(),
      attendanceService.overview(),
      leaveService.requests({ scope: 'all', perPage: 200 }),
      employeeService.list({ perPage: 200 }),
      employeeService.growth(),
      attendanceService.rateTrend(),
      leaveService.trend(),
    ]);
    if (role === 'dept_manager') {
      return { mode: 'department', summary, headcount, attendance, leave, people, growth, attendanceTrend, leaveTrend };
    }
    const [payroll, runs] = await Promise.all([payrollService.trend(), payrollService.runs()]);
    return { mode: 'hr', summary, headcount, attendance, payroll, runs, leave, people, growth, attendanceTrend, leaveTrend };
  }, [role]);

  const departments = useMemo(() => ['All', ...new Set((data?.people || []).map((person) => person.department))], [data]);

  if (loading) return <Loader label="Loading reports…" />;
  if (error) return <ErrorState description={error} onRetry={reload} />;

  if (data.mode === 'payroll') {
    const latest = data.runs[0];
    return (
      <div>
        <PageHeader title="Payroll reports" description="Payroll runs and payment totals from your organisation database." />
        <div className="grid gap-4 sm:grid-cols-3">
          <StatCard label="Payroll runs" value={data.runs.length} icon={Wallet} tone="brand" hint="Recorded periods" />
          <StatCard label="Latest gross" value={currency(latest?.gross || 0)} icon={CalendarDays} tone="dark" hint={latest?.period || 'No runs yet'} />
          <StatCard label="Latest net" value={currency(latest?.net || 0)} icon={CalendarCheck} tone="success" hint={latest?.status || 'No runs yet'} />
        </div>
        <ChartCard className="mt-5" title="Gross and net payroll" subtitle="Recorded payroll periods">
          <GroupedBar data={data.payroll} keys={[{ key: 'gross', label: 'Gross', color: '#5B2BEF' }, { key: 'net', label: 'Net', color: '#A78BFA' }]} formatter={(value) => currency(value)} height={260} />
        </ChartCard>
        <section className="card mt-5 overflow-x-auto p-5">
          <h2 className="mb-4 text-[15px] font-semibold text-ink">Payroll history</h2>
          <table className="w-full min-w-[600px] text-left text-[12.5px]">
            <thead><tr className="border-b border-[#ECE9F6] text-[11px] uppercase tracking-wide text-ink-muted"><th className="pb-3">Period</th><th className="pb-3">Employees</th><th className="pb-3">Gross</th><th className="pb-3">Deductions</th><th className="pb-3">Net</th><th className="pb-3">Status</th></tr></thead>
            <tbody>{data.runs.map((run) => <tr key={run.id} className="border-b border-[#F0EDF8]"><td className="py-3">{run.period}</td><td>{run.employees}</td><td>{currency(run.gross)}</td><td>{currency(run.deductions)}</td><td>{currency(run.net)}</td><td>{run.status}</td></tr>)}</tbody>
          </table>
        </section>
      </div>
    );
  }

  if (data.mode === 'department') {
    const { summary, headcount, attendance, leave, people, growth, attendanceTrend, leaveTrend } = data;
    const present = attendance.summary.present || 0;
    const expected = attendance.summary.expected || 0;
    const attendanceRate = expected ? Math.round((present / expected) * 100) : 0;
    return (
      <div>
        <PageHeader title="Department reports" description="Attendance, leave and workforce information for your assigned department." />
        <div className="grid gap-4 sm:grid-cols-3">
          <StatCard label="Employees" value={people.length} icon={Users} tone="brand" hint="Assigned department" />
          <StatCard label="Attendance today" value={attendanceRate} suffix="%" icon={CalendarCheck} tone="success" hint={present + ' of ' + expected + ' recorded'} />
          <StatCard label="Leave requests" value={leave.length} icon={CalendarDays} tone="warning" hint={leave.filter((request) => request.status === 'Pending').length + ' pending'} />
        </div>
        <div className="mt-5 grid gap-5 lg:grid-cols-2">
          <ChartCard title="Employee growth" subtitle="Department headcount over time"><TrendArea data={growth} dataKey="value" xKey="label" name="Employees" formatter={(value) => value + ' employees'} height={250} /></ChartCard>
          <ChartCard title="Attendance rate" subtitle="Department attendance trend"><TrendArea data={attendanceTrend} dataKey="value" name="Attendance rate" formatter={(value) => value + '%'} height={250} /></ChartCard>
          <ChartCard title="Leave usage" subtitle="Monthly requests by status"><GroupedBar data={leaveTrend} keys={[{ key: 'approved', label: 'Approved', color: '#16A36A' }, { key: 'pending', label: 'Pending', color: '#F59E0B' }, { key: 'rejected', label: 'Rejected', color: '#EF4444' }]} height={250} /></ChartCard>
          <ChartCard title="Employees by department" subtitle="Only records visible in your assigned scope"><Donut data={headcount} height={250} formatter={(value) => value + ' employees'} /></ChartCard>
        </div>
      </div>
    );
  }

  const { summary, headcount, attendance, payroll, runs, leave, people, growth, attendanceTrend, leaveTrend } = data;
  const periodMonths = period === 'This year' ? 12 : 6;
  const selectedGrowth = growth.slice(-Math.min(periodMonths, growth.length));
  const selectedAttendanceTrend = attendanceTrend.slice(-Math.min(periodMonths, attendanceTrend.length));
  const payrollTrend = payroll.slice(-Math.min(periodMonths, payroll.length));
  const filteredPeople = department === 'All' ? people : people.filter((person) => person.department === department);
  const filteredHeadcount = department === 'All' ? headcount : headcount.filter((item) => item.label === department);
  const filteredAttendance = department === 'All' ? attendance.records : attendance.records.filter((record) => record.department === department);
  const filteredLeave = department === 'All' ? leave : leave.filter((request) => request.department === department);
  const presentCount = attendance.summary.present;
  const totalAttendance = attendance.summary.expected;
  const rate = totalAttendance ? Math.round((presentCount / totalAttendance) * 100) : 0;
  const latestRun = runs.find((run) => run.status === 'Paid') || runs[0];

  const exportWorkforce = () => exportToCsv('workforce-report', filteredPeople, [
    ['Employee ID', 'employeeId'], ['Name', 'name'], ['Department', 'department'],
    ['Position', 'position'], ['Employment type', 'employmentType'], ['Status', 'status'],
  ]);
  const exportAttendance = () => exportToCsv('attendance-report', filteredAttendance, [
    ['Employee ID', 'employeeId'], ['Name', 'name'], ['Department', 'department'],
    ['Date', 'date'], ['Check in', 'checkIn'], ['Check out', 'checkOut'], ['Status', 'status'],
  ]);
  const exportPayroll = () => exportToCsv('payroll-report', runs, [
    ['Period', 'period'], ['Run date', 'runDate'], ['Employees', 'employees'],
    ['Gross pay', 'gross'], ['Deductions', 'deductions'], ['Net pay', 'net'], ['Status', 'status'],
  ]);
  const exportLeave = () => exportToCsv('leave-report', filteredLeave, [
    ['Employee ID', 'employeeId'], ['Name', 'name'], ['Department', 'department'],
    ['Type', 'type'], ['Start date', 'start'], ['End date', 'end'], ['Days', 'days'], ['Status', 'status'],
  ]);

  return (
    <div>
      <PageHeader
        title="Reports & Analytics"
        description="Workforce, attendance, payroll, leave and department insights in one place."
        actions={
          <>
            <FilterDropdown label="Period" options={PERIODS} value={period} onChange={setPeriod} />
            <FilterDropdown label="Department" options={departments.slice(1)} value={department} onChange={setDepartment} />
            <Button variant="outline" icon={Printer} onClick={() => printDocument('HRMS Reports', '<h1>Reports & Analytics</h1><p>Use the report export buttons to download workforce, attendance, payroll and leave data.</p>')}>Print</Button>
          </>
        }
      />

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Employees" value={filteredPeople.length} delta={summary.totalEmployeesChange} icon={Users} tone="brand" hint="Current workforce" />
        <StatCard label="Attendance today" value={rate} suffix="%" delta={summary.attendanceRateChange} icon={CalendarCheck} tone="success" hint={`${presentCount} of ${totalAttendance} recorded`} />
        <StatCard label="Monthly payroll" value={currency(summary.monthlyPayroll)} delta={summary.monthlyPayrollChange} icon={Wallet} tone="dark" hint={latestRun?.period || 'Latest run'} />
        <StatCard label="Leave requests" value={filteredLeave.length} icon={CalendarDays} tone="warning" hint={`${filteredLeave.filter((request) => request.status === 'Pending').length} pending`} />
      </div>

      <div className="mt-5 grid gap-5 lg:grid-cols-2">
        <ChartCard title="Employee growth" subtitle={`${period}: workforce headcount over time`} action={<Button size="sm" variant="ghost" icon={Download} onClick={exportWorkforce}>Export</Button>}>
          <TrendArea data={selectedGrowth} dataKey="value" xKey="label" name="Employees" formatter={(value) => `${value} employees`} height={250} />
        </ChartCard>
        <ChartCard title="Attendance rate" subtitle="Monthly attendance trend" action={<Button size="sm" variant="ghost" icon={Download} onClick={exportAttendance}>Export</Button>}>
          <TrendArea data={selectedAttendanceTrend} dataKey="value" name="Attendance rate" formatter={(value) => `${value}%`} height={250} />
        </ChartCard>
        <ChartCard title="Payroll" subtitle="Gross and net payroll by month" action={<Button size="sm" variant="ghost" icon={Download} onClick={exportPayroll}>Export</Button>}>
          <GroupedBar data={payrollTrend} keys={[{ key: 'gross', label: 'Gross', color: '#5B2BEF' }, { key: 'net', label: 'Net', color: '#A78BFA' }]} formatter={(value) => currency(value)} height={260} />
        </ChartCard>
        <ChartCard title="Leave usage" subtitle="Monthly requests by status" action={<Button size="sm" variant="ghost" icon={Download} onClick={exportLeave}>Export</Button>}>
          <GroupedBar data={leaveTrend.slice(-Math.min(periodMonths, leaveTrend.length))} keys={[{ key: 'approved', label: 'Approved', color: '#16A36A' }, { key: 'pending', label: 'Pending', color: '#F59E0B' }, { key: 'rejected', label: 'Rejected', color: '#EF4444' }]} height={260} />
        </ChartCard>
        <ChartCard title="Department headcount" subtitle={department === 'All' ? 'Employees by department' : `${department} workforce mix`}>
          <Donut data={filteredHeadcount} height={250} formatter={(value) => `${value} employees`} />
        </ChartCard>
        <ChartCard title="Attendance by department" subtitle="Present, late and absent records today">
          <Bars data={attendance.byDepartment.filter((item) => department === 'All' || item.name === department).map((item) => ({ label: item.name, value: item.rate }))} xKey="label" color="#5B2BEF" horizontal formatter={(value) => `${value}%`} height={260} />
        </ChartCard>
      </div>

      <section className="card mt-5 p-5">
        <div className="mb-4 flex flex-wrap items-start justify-between gap-3">
          <div>
            <h2 className="text-[15px] font-semibold text-ink">Department workforce</h2>
            <p className="mt-1 text-[12.5px] text-ink-muted">Current employee count and active status by department</p>
          </div>
          <Button size="sm" variant="outline" icon={Download} onClick={exportWorkforce}>Export workforce</Button>
        </div>
        <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
          {filteredHeadcount.map((item) => {
            const team = filteredPeople.filter((person) => person.department === item.label);
            const active = team.filter((person) => person.status === 'Active').length;
            return (
              <div key={item.label} className="rounded-xl border border-[#ECE9F6] p-4">
                <div className="flex items-center gap-2">
                  <span className="h-2.5 w-2.5 rounded-full" style={{ background: item.color }} />
                  <p className="min-w-0 flex-1 truncate text-[12.5px] font-semibold text-ink">{item.label}</p>
                  <Building2 size={14} className="text-ink-muted" />
                </div>
                <p className="mt-3 text-[22px] font-bold leading-none text-ink">{team.length || item.value}</p>
                <p className="mt-1 text-[11.5px] text-ink-muted">{active} active employees</p>
              </div>
            );
          })}
        </div>
      </section>
      <p className="mt-3 text-[11px] text-ink-muted">Payroll figures are marked illustrative when configured with demo statutory tables. Report generated {dateShort(new Date().toISOString())}.</p>
    </div>
  );
}
