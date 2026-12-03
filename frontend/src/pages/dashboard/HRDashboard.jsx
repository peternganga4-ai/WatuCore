import { Link } from 'react-router-dom';
import { UserPlus, ClipboardList } from 'lucide-react';
import PageHeader from '../../components/layout/PageHeader';
import Button from '../../components/common/Button';
import { Loader } from '../../components/common/Spinner';
import ErrorState from '../../components/common/ErrorState';
import { dateShort } from '../../utils/format';
import { useAuth } from '../../context/AuthContext';
import { canAccess } from '../../utils/permissions';
import { useTenant } from '../../context/TenantContext';
import { useNotifications } from '../../context/NotificationContext';
import { useHrDashboard } from './hr/useHrDashboard';
import WelcomeStrip from './hr/WelcomeStrip';
import HrKpis from './hr/HrKpis';
import AttendanceCharts from './hr/AttendanceCharts';
import QuickActions from './hr/QuickActions';
import ActivityAndEvents from './hr/ActivityAndEvents';
import EmploymentMix from './hr/EmploymentMix';

/** The workspace home for admin, HR, department-manager and payroll roles. */
export default function HRDashboard() {
  const { user, role } = useAuth();
  const { org } = useTenant();
  const { unreadCount } = useNotifications();
  const { data, loading, error, reload } = useHrDashboard(role);

  if (loading) return <Loader label="Loading your workspace…" />;
  if (error) return <ErrorState description={error} onRetry={reload} />;

  const { stats, headcount, mix, activity, events, trend, rateTrend, canViewAttendance, canViewAudit } = data;
  const firstName = user?.name?.split(' ')[0] || 'there';
  const pending = events.filter((e) => e.tone === 'warning' || e.tone === 'danger').length;

  return (
    <div>
      <PageHeader
        title={`Karibu, ${firstName}`}
        description={`Here is what is happening across ${org.name} today, ${dateShort(new Date())}.`}
        breadcrumbs={false}
        actions={
          <>
            {role !== 'payroll_officer' && (
              <Button variant="outline" icon={ClipboardList} as={Link} to="/app/reports">View reports</Button>
            )}
            {['company_admin', 'hr_manager'].includes(role) && (
              <Button icon={UserPlus} as={Link} to="/app/employees/new">Add employee</Button>
            )}
          </>
        }
      />

      <WelcomeStrip pendingLeave={stats.pendingLeave} unreadCount={unreadCount} pending={pending}
        canReviewLeave={canAccess(role, '/app/leave')} />
      <HrKpis stats={stats} canViewAttendance={canViewAttendance} />
      {canViewAttendance && (
        <AttendanceCharts trend={trend} headcount={headcount} totalEmployees={stats.totalEmployees}
          rateTrend={rateTrend} />
      )}
      <QuickActions role={role} />
      {canViewAudit && <ActivityAndEvents activity={activity} events={events} />}
      <EmploymentMix mix={mix} totalEmployees={stats.totalEmployees} />
    </div>
  );
}
