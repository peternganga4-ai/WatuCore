import { Link } from 'react-router-dom';
import { Award, CalendarCheck, CalendarDays, Wallet } from 'lucide-react';
import PageHeader from '../../components/layout/PageHeader';
import StatCard from '../../components/common/StatCard';
import Button from '../../components/common/Button';
import { Loader } from '../../components/common/Spinner';
import ErrorState from '../../components/common/ErrorState';
import { useAuth } from '../../context/AuthContext';
import { dateLong } from '../../utils/format';
import { leaveCard, payslipCard } from './employee/summaryCards';
import { useEmployeeDashboard } from './employee/useEmployeeDashboard';
import RecentLists from './employee/RecentLists';
import GoalsCard from './employee/GoalsCard';

/** The employee's home: own attendance, leave, payslip and goals only. */
export default function EmployeeDashboard() {
  const { user } = useAuth();
  const { data, loading, error, reload } = useEmployeeDashboard(user?.employeeId);

  if (loading) return <Loader label="Loading your dashboard…" />;
  if (error) return <ErrorState description={error} onRetry={reload} />;

  const { summary, attendance, leave, goals } = data;
  const firstName = user?.name?.split(' ')[0] || 'there';
  const leaveTile = leaveCard(summary);
  const payslipTile = payslipCard(summary);

  return (
    <div>
      <PageHeader
        title={`${summary.greeting}, ${firstName}`}
        description={`Here is your work snapshot for ${dateLong(new Date().toISOString())}.`}
        breadcrumbs={false}
        actions={(
          <Button variant="outline" icon={CalendarDays} as={Link} to="/app/leave">Request leave</Button>
        )}
      />

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Attendance this month" value={summary.attendanceThisMonth}
          suffix={` / ${summary.attendanceTarget}`} icon={CalendarCheck} tone="brand"
          hint="Days clocked in / working days" />
        <StatCard label="Leave balance" value={leaveTile.value} suffix={leaveTile.suffix}
          icon={CalendarDays} tone="success" hint={leaveTile.hint} />
        <StatCard label="Latest payslip" value={payslipTile.value} icon={Wallet} tone="dark"
          hint={payslipTile.hint} />
        <StatCard label="Goals on track" value={summary.goalsOnTrack} icon={Award} tone="warning"
          hint="This review cycle" />
      </div>

      <RecentLists attendance={attendance.slice(0, 4)} leave={leave.slice(0, 3)} />
      <GoalsCard goals={goals} />
    </div>
  );
}
