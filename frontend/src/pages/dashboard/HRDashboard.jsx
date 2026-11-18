import { Link, useNavigate } from 'react-router-dom';
import {
  Users, CalendarCheck, CalendarOff, Wallet, UserPlus, ClipboardList,
  ArrowRight, Sparkles, Clock, ChevronRight, TrendingUp, Briefcase,
} from 'lucide-react';
import PageHeader from '../../components/layout/PageHeader';
import StatCard from '../../components/common/StatCard';
import ChartCard, { LegendItem } from '../../components/charts/ChartCard';
import { TrendArea, GroupedBar, Donut } from '../../components/charts';
import Button from '../../components/common/Button';
import Badge from '../../components/common/Badge';
import Avatar from '../../components/common/Avatar';
import { Loader } from '../../components/common/Spinner';
import ErrorState from '../../components/common/ErrorState';
import useAsync from '../../hooks/useAsync';
import { dashboardService } from '../../services/dashboard';
import { attendanceService } from '../../services/attendance';

import { currency, relative, dateShort, time } from '../../utils/format';
import { useAuth } from '../../context/AuthContext';
import { useTenant } from '../../context/TenantContext';
import { useNotifications } from '../../context/NotificationContext';

const ACTIVITY_ICONS = {
  leave: { icon: CalendarOff, tone: 'bg-warning/10 text-[#B45309]' },
  employee: { icon: UserPlus, tone: 'bg-brand-pale text-brand' },
  payroll: { icon: Wallet, tone: 'bg-success/10 text-success' },
  performance: { icon: TrendingUp, tone: 'bg-info/10 text-info' },
  recruitment: { icon: Briefcase, tone: 'bg-brand-deep/10 text-brand-deep' },
  attendance: { icon: CalendarCheck, tone: 'bg-brand-pale text-brand-deep' },
};

const quickActions = [
  { label: 'Add employee', description: 'Onboard a new hire', icon: UserPlus, to: '/app/employees/new', tone: 'bg-brand text-white' },
  { label: 'Record attendance', description: 'Manual clock-in', icon: CalendarCheck, to: '/app/attendance?action=manual', tone: 'bg-brand-pale text-brand-deep' },
  { label: 'Manage leave', description: 'Review pending requests', icon: CalendarOff, to: '/app/leave', tone: 'bg-warning/10 text-[#B45309]' },
  { label: 'Process payroll', description: 'Current payroll cycle', icon: Wallet, to: '/app/payroll', tone: 'bg-success/10 text-success' },
];

export default function HRDashboard() {
  const { user, role } = useAuth();
  const { org } = useTenant();
  const { unreadCount } = useNotifications();
  const navigate = useNavigate();

  const { data, loading, error, reload } = useAsync(async () => {
    const canViewAttendance = ['company_admin', 'hr_manager', 'dept_manager'].includes(role);
    const canViewAudit = ['company_admin', 'hr_manager'].includes(role);
    const [stats, headcount, mix, activity, events, trend, rateTrend] = await Promise.all([
      dashboardService.hrSummary(),
      dashboardService.headcount(),
      dashboardService.employmentMix(),
      canViewAudit ? dashboardService.activity() : Promise.resolve([]),
      dashboardService.events(),
      canViewAttendance ? attendanceService.weeklyTrend() : Promise.resolve([]),
      canViewAttendance ? attendanceService.rateTrend() : Promise.resolve([]),
    ]);
    return { stats, headcount, mix, activity, events, trend, rateTrend, canViewAttendance, canViewAudit };
  }, [role]);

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
            {role !== 'payroll_officer' && <Button variant="outline" icon={ClipboardList} as={Link} to="/app/reports">View reports</Button>}
            {['company_admin', 'hr_manager'].includes(role) && <Button icon={UserPlus} as={Link} to="/app/employees/new">Add employee</Button>}
          </>
        }
      />

      {/* Welcome strip */}
      <div className="mb-5 flex flex-col gap-3 rounded-2xl border border-brand-light/40 bg-brand-pale/60 px-5 py-4 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex items-start gap-3">
          <span className="grid h-9 w-9 shrink-0 place-items-center rounded-xl bg-white text-brand shadow-sm">
            <Sparkles size={17} />
          </span>
          <div>
            <p className="text-[13.5px] font-semibold text-brand-deep">
              {stats.pendingLeave} leave requests and {unreadCount} unread notifications need your attention
            </p>
            <p className="mt-0.5 text-[12.5px] text-ink-muted">
              {pending} upcoming deadlines fall in the next two weeks — Upcoming deadlines are based on current workspace records.
            </p>
          </div>
        </div>
        <Button size="sm" variant="secondary" as={Link} to="/app/leave" iconRight={ArrowRight}>
          Review leave
        </Button>
      </div>

      {/* KPIs */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Total employees" value={stats.totalEmployees} delta={stats.totalEmployeesChange} icon={Users} tone="brand" />
        {canViewAttendance && <StatCard label="Attendance rate" value={stats.attendanceRate} suffix="%" delta={stats.attendanceRateChange} icon={CalendarCheck} tone="success" />}
        <StatCard label="Pending leave requests" value={stats.pendingLeave} delta={stats.pendingLeaveChange} invertDelta icon={CalendarOff} tone="warning" />
        <StatCard label="Monthly payroll" value={currency(stats.monthlyPayroll)} delta={stats.monthlyPayrollChange} icon={Wallet} tone="dark" />
      </div>

      {/* Charts */}
      {canViewAttendance && <div className="mt-5 grid gap-5 lg:grid-cols-3">
        <ChartCard
          className="lg:col-span-2"
          title="Attendance trends"
          subtitle="Daily attendance split for the current week"
          action={<Badge tone="brand" dot>This week</Badge>}
          legend={
            <>
              <LegendItem color="#5B2BEF" label="Present" />
              <LegendItem color="#F59E0B" label="Late" />
              <LegendItem color="#EF4444" label="Absent" />
            </>
          }
        >
          <GroupedBar
            data={trend}
            keys={[
              { key: 'present', label: 'Present', color: '#5B2BEF' },
              { key: 'late', label: 'Late', color: '#F59E0B' },
              { key: 'absent', label: 'Absent', color: '#EF4444' },
            ]}
            height={272}
          />
        </ChartCard>

        <ChartCard
          title="Employee overview"
          subtitle={`${stats.totalEmployees} people across ${headcount.length} departments`}
        >
          <Donut data={headcount} height={220} innerRadius={58} outerRadius={84} showLegend={false} />
          <ul className="mt-4 grid grid-cols-2 gap-x-4 gap-y-2">
            {headcount.map((d) => (
              <li key={d.label} className="flex items-center justify-between gap-2 text-[12px]">
                <span className="inline-flex min-w-0 items-center gap-1.5 text-ink-muted">
                  <span className="h-2 w-2 shrink-0 rounded-full" style={{ background: d.color }} />
                  <span className="truncate">{d.label}</span>
                </span>
                <span className="font-semibold text-ink">{d.value}</span>
              </li>
            ))}
          </ul>
        </ChartCard>
      </div>}

      {canViewAttendance && <div className="mt-5 grid gap-5 lg:grid-cols-3">
        <ChartCard
          className="lg:col-span-2"
          title="Attendance rate"
          subtitle="Monthly average across all employees"
          action={<span className="text-[11.5px] font-semibold text-success">Recorded monthly rate</span>}
        >
          <TrendArea data={rateTrend} height={214} formatter={(v) => `${v}%`} name="Attendance rate" />
        </ChartCard>
      </div>}

      <div className="mt-5 grid gap-5 lg:grid-cols-3">
        {/* Quick actions */}
        <section className="card p-5">
          <h3 className="text-[15px] font-semibold text-ink">Quick actions</h3>
          <p className="mt-1 text-[12.5px] text-ink-muted">The four things HR does most often.</p>
          <div className="mt-4 grid gap-2">
            {quickActions.filter((a) => {
              if (a.label === 'Add employee') return ['company_admin', 'hr_manager'].includes(role);
              if (a.label === 'Record attendance') return ['company_admin', 'hr_manager', 'dept_manager'].includes(role);
              if (a.label === 'Process payroll') return ['company_admin', 'hr_manager', 'payroll_officer'].includes(role);
              return true;
            }).map((a) => (
              <button
                key={a.label}
                onClick={() => navigate(a.to)}
                className="group flex items-center gap-3 rounded-xl border border-[#ECE9F6] px-3 py-2.5 text-left transition hover:border-brand/40 hover:bg-[#FBFAFE]"
              >
                <span className={`grid h-9 w-9 shrink-0 place-items-center rounded-lg ${a.tone}`}>
                  <a.icon size={16} />
                </span>
                <span className="min-w-0 flex-1">
                  <span className="block text-[13px] font-semibold text-ink">{a.label}</span>
                  <span className="block text-[11.5px] text-ink-muted">{a.description}</span>
                </span>
                <ChevronRight size={15} className="shrink-0 text-[#C7C2DC] transition group-hover:translate-x-0.5 group-hover:text-brand" />
              </button>
            ))}
          </div>
        </section>
      </div>

      {/* Activity + events */}
      {canViewAudit && <div className="mt-5 grid gap-5 lg:grid-cols-3">
        <section className="card lg:col-span-2">
          <div className="flex items-center justify-between gap-3 border-b border-[#F0EDF8] px-5 py-4">
            <div>
              <h3 className="text-[15px] font-semibold text-ink">Recent activities</h3>
              <p className="mt-0.5 text-[12.5px] text-ink-muted">Latest changes recorded in the workspace</p>
            </div>
            <Button variant="ghost" size="sm" as={Link} to="/app/notifications" iconRight={ArrowRight}>All activity</Button>
          </div>
          <ul className="divide-y divide-[#F5F3FB]">
            {activity.map((a) => {
              const meta = ACTIVITY_ICONS[a.type] || ACTIVITY_ICONS.employee;
              return (
                <li key={a.id} className="flex items-start gap-3 px-5 py-3.5">
                  <span className={`mt-0.5 grid h-8 w-8 shrink-0 place-items-center rounded-lg ${meta.tone}`}>
                    <meta.icon size={15} />
                  </span>
                  <div className="min-w-0 flex-1">
                    <p className="text-[13px] font-semibold leading-snug text-ink">{a.title}</p>
                    <p className="text-[12.5px] leading-snug text-ink-muted">{a.detail}</p>
                  </div>
                  <div className="shrink-0 text-right">
                    <p className="text-[11.5px] text-ink-muted">{relative(a.time)}</p>
                    <p className="text-[11px] text-[#A5A2BC]">{a.actor}</p>
                  </div>
                </li>
              );
            })}
          </ul>
        </section>

        <section className="card">
          <div className="border-b border-[#F0EDF8] px-5 py-4">
            <h3 className="text-[15px] font-semibold text-ink">Upcoming events</h3>
            <p className="mt-0.5 text-[12.5px] text-ink-muted">Deadlines and runs ahead</p>
          </div>
          <ul className="divide-y divide-[#F5F3FB]">
            {events.map((e) => (
              <li key={e.id} className="flex items-start gap-3 px-5 py-3.5">
                <span className="grid h-9 w-9 shrink-0 place-items-center rounded-lg bg-[#FBFAFE] text-ink-muted ring-1 ring-inset ring-[#ECE9F6]">
                  <Clock size={15} />
                </span>
                <div className="min-w-0 flex-1">
                  <p className="text-[12.5px] font-semibold leading-snug text-ink">{e.title}</p>
                  <p className="mt-0.5 text-[11.5px] text-ink-muted">{dateShort(e.date)}</p>
                </div>
                <Badge tone={e.tone}>{e.type}</Badge>
              </li>
            ))}
          </ul>
          <div className="border-t border-[#F0EDF8] p-4">
            <Button variant="outline" size="sm" fullWidth as={Link} to="/app/recruitment" iconRight={ArrowRight}>
              Open recruitment pipeline
            </Button>
          </div>
        </section>
      </div>}

      {/* Employment mix */}
      <div className="mt-5 grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
        {mix.map((m) => (
          <div key={m.label} className="card flex items-center gap-3 p-4">
            <span className="h-9 w-1 rounded-full" style={{ background: m.color }} />
            <div>
              <p className="text-[12px] text-ink-muted">{m.label}</p>
              <p className="text-[18px] font-bold leading-tight text-ink">{m.value}</p>
            </div>
            <span className="ml-auto text-[11.5px] font-semibold text-ink-muted">
              {Math.round((m.value / stats.totalEmployees) * 100)}%
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}
