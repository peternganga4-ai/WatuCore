import { Link } from 'react-router-dom';
import { Award, CalendarCheck, CalendarDays, Clock3, Wallet, ArrowRight } from 'lucide-react';
import PageHeader from '../../components/layout/PageHeader';
import StatCard from '../../components/common/StatCard';
import Card from '../../components/common/Card';
import Button from '../../components/common/Button';
import Badge, { StatusBadge } from '../../components/common/Badge';
import ProgressBar from '../../components/common/ProgressBar';
import { Loader } from '../../components/common/Spinner';
import ErrorState from '../../components/common/ErrorState';
import useAsync from '../../hooks/useAsync';
import { useAuth } from '../../context/AuthContext';
import { dashboardService } from '../../services/dashboard';
import { attendanceService } from '../../services/attendance';
import { leaveService } from '../../services/leave';
import { performanceService } from '../../services/performance';
import { currency, dateLong, dateShort } from '../../utils/format';

function listOrEmpty(value, label) {
  if (Array.isArray(value)) return value;
  throw new TypeError(`${label} response must be an array.`);
}

export default function EmployeeDashboard() {
  const { user } = useAuth();
  const employeeId = user?.employeeId;
  const { data, loading, error, reload } = useAsync(async () => {
    const [summary, attendance, leave, goals] = await Promise.all([
      dashboardService.employeeSummary(),
      attendanceService.history(employeeId),
      leaveService.requests(),
      performanceService.goals(employeeId),
    ]);
    return {
      summary,
      // The attendance endpoint already scopes history to this employee.
      // Its history rows omit employeeId, so do not filter them a second time.
      attendance: listOrEmpty(attendance, 'Attendance history'),
      leave: listOrEmpty(leave, 'Leave requests'),
      goals: listOrEmpty(goals, 'Performance goals'),
    };
  }, [employeeId]);

  if (loading) return <Loader label="Loading your dashboard…" />;
  if (error) return <ErrorState description={error} onRetry={reload} />;

  const { summary, attendance, leave, goals } = data;
  const firstName = user?.name?.split(' ')[0] || 'there';
  const latestAttendance = attendance.slice(0, 4);
  const recentLeave = leave.slice(0, 3);

  return (
    <div>
      <PageHeader
        title={`${summary.greeting}, ${firstName}`}
        description={`Here is your work snapshot for ${dateLong(new Date().toISOString())}.`}
        breadcrumbs={false}
        actions={<Button variant="outline" icon={CalendarDays} as={Link} to="/app/leave">Request leave</Button>}
      />

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Attendance this month" value={summary.attendanceThisMonth} suffix={` / ${summary.attendanceTarget}`} icon={CalendarCheck} tone="brand" hint="Days recorded" />
        <StatCard label="Leave balance" value={summary.leaveBalance} suffix=" days" icon={CalendarDays} tone="success" hint="Available to request" />
        <StatCard label="Next payslip" value={dateShort(summary.nextPayslip)} icon={Wallet} tone="dark" hint={currency(summary.nextPayslipAmount)} />
        <StatCard label="Goals on track" value={summary.goalsOnTrack} icon={Award} tone="warning" hint="This review cycle" />
      </div>

      <div className="mt-5 grid gap-5 lg:grid-cols-2">
        <Card header={{ title: 'Attendance', subtitle: 'Your latest recorded work days', action: <Button size="sm" variant="ghost" as={Link} to="/app/attendance" iconRight={ArrowRight}>View all</Button> }}>
          {latestAttendance.length ? (
            <ul className="divide-y divide-[#F0EDF8]">
              {latestAttendance.map((record) => (
                <li key={record.id} className="flex items-center justify-between gap-3 py-3 first:pt-0 last:pb-0">
                  <div>
                    <p className="text-[13px] font-semibold text-ink">{dateShort(record.date)}</p>
                    <p className="mt-0.5 text-[11.5px] text-ink-muted">{record.checkIn || 'No clock-in'}{record.checkOut ? ` – ${record.checkOut}` : ''}</p>
                  </div>
                  <StatusBadge status={record.status} />
                </li>
              ))}
            </ul>
          ) : <p className="text-[13px] text-ink-muted">No attendance records yet.</p>}
        </Card>

        <Card header={{ title: 'Leave requests', subtitle: 'Your recent requests', action: <Button size="sm" variant="ghost" as={Link} to="/app/leave" iconRight={ArrowRight}>Manage leave</Button> }}>
          {recentLeave.length ? (
            <ul className="divide-y divide-[#F0EDF8]">
              {recentLeave.map((request) => (
                <li key={request.id} className="flex items-center justify-between gap-3 py-3 first:pt-0 last:pb-0">
                  <div>
                    <p className="text-[13px] font-semibold text-ink">{request.type} leave</p>
                    <p className="mt-0.5 text-[11.5px] text-ink-muted">{dateShort(request.start)} · {request.days} {request.days === 1 ? 'day' : 'days'}</p>
                  </div>
                  <StatusBadge status={request.status} />
                </li>
              ))}
            </ul>
          ) : <p className="text-[13px] text-ink-muted">You have no leave requests.</p>}
        </Card>
      </div>

      <Card className="mt-5" header={{ title: 'Performance goals', subtitle: 'Progress on your current goals', action: <Badge tone="brand">{goals.length} goals</Badge> }}>
        <div className="grid gap-4 sm:grid-cols-2">
          {goals.map((goal) => (
            <div key={goal.id} className="rounded-xl border border-[#ECE9F6] p-4">
              <div className="flex items-start justify-between gap-3">
                <p className="text-[13px] font-semibold text-ink">{goal.title}</p>
                <Badge tone={goal.status === 'At Risk' ? 'warning' : goal.status === 'Completed' ? 'success' : 'brand'}>{goal.status}</Badge>
              </div>
              <div className="mt-3 flex items-center gap-2">
                <ProgressBar value={goal.progress} />
                <span className="shrink-0 text-[11.5px] font-semibold text-ink-muted">{goal.progress}%</span>
              </div>
              <p className="mt-2 flex items-center gap-1 text-[11.5px] text-ink-muted"><Clock3 size={12} /> Due {dateShort(goal.due)}</p>
            </div>
          ))}
        </div>
      </Card>
    </div>
  );
}
