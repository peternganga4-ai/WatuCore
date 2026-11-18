import { useEffect, useMemo, useState } from 'react';
import {
  LogIn, LogOut, PenLine, Download, Clock3, UserCheck, UserX, Timer, CalendarDays,
} from 'lucide-react';
import PageHeader from '../../components/layout/PageHeader';
import StatCard from '../../components/common/StatCard';
import ChartCard from '../../components/charts/ChartCard';
import Card from '../../components/common/Card';
import { Input } from '../../components/common/Input';
import Button from '../../components/common/Button';
import Badge, { StatusBadge } from '../../components/common/Badge';
import Avatar from '../../components/common/Avatar';
import Modal from '../../components/common/Modal';
import Tabs from '../../components/common/Tabs';
import SearchBar from '../../components/tables/SearchBar';
import FilterDropdown from '../../components/tables/FilterDropdown';
import DataTable from '../../components/tables/DataTable';
import EmptyState from '../../components/common/EmptyState';
import ErrorState from '../../components/common/ErrorState';
import { Loader } from '../../components/common/Spinner';
import { TrendArea } from '../../components/charts';
import useAsync, { useAction } from '../../hooks/useAsync';
import { attendanceService } from '../../services/attendance';
import { dateShort } from '../../utils/format';
import { exportToCsv } from '../../utils/export';
import { useUI } from '../../context/UIContext';
import { useAuth } from '../../context/AuthContext';
import { employeeService } from '../../services/employees';
import cn from '../../utils/cn';

export default function AttendancePage() {
  const { toast } = useUI();
  const { user, role } = useAuth();
  const [tab, setTab] = useState('records');
  const [query, setQuery] = useState('');
  const [status, setStatus] = useState('All');
  const [department, setDepartment] = useState('All');
  const [manualOpen, setManualOpen] = useState(false);
  const [manual, setManual] = useState({ employee: '', date: new Date().toISOString().slice(0, 10), checkIn: '08:30', checkOut: '17:30', note: '' });
  const [clockedIn, setClockedIn] = useState(false);
  const [clockInTime, setClockInTime] = useState(null);

  const { data, loading, error, reload, setData } = useAsync(
    () => attendanceService.overview(),
    []
  );
  const { data: directory } = useAsync(() => ['hr_manager', 'company_admin'].includes(role) ? employeeService.list({ perPage: 200 }) : Promise.resolve([]), [role]);
  const canManual = ['hr_manager', 'company_admin'].includes(role);
  const canViewCalendar = ['hr_manager', 'company_admin', 'dept_manager'].includes(role);
  const { data: calendarData } = useAsync(() => canViewCalendar ? attendanceService.calendar() : Promise.resolve(null), [canViewCalendar]);

  const records = data?.records || [];
  const summary = data?.summary || {};
  const hourly = data?.trend || [];
  const departments = data?.byDepartment || [];

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return records.filter((r) => {
      const matchQ = !q || r.name.toLowerCase().includes(q) || (r.department || '').toLowerCase().includes(q);
      const matchS = status === 'All' || r.status === status;
      const matchD = department === 'All' || r.department === department;
      return matchQ && matchS && matchD;
    });
  }, [records, query, status, department]);

  const clockAction = useAction((payload) => attendanceService.clockIn(payload));
  const clockOutAction = useAction(() => attendanceService.clockOut());

  useEffect(() => {
    const ownRecord = records.find((record) => record.employeeId === user?.employeeId && record.date === new Date().toISOString().slice(0, 10));
    if (!ownRecord) return;
    if (ownRecord.checkIn && !ownRecord.checkOut) {
      const [hours, minutes] = ownRecord.checkIn.split(':').map(Number);
      const start = new Date(); start.setHours(hours, minutes, 0, 0);
      setClockInTime(start); setClockedIn(true);
    } else if (ownRecord.checkOut) {
      setClockInTime(null); setClockedIn(false);
    }
  }, [records, user?.employeeId]);

  const handleClock = async () => {
    if (!clockedIn) {
      const now = new Date();
      const result = await clockAction.run();
      if (!result) return;
      setClockInTime(now);
      setClockedIn(true);
      setData(await attendanceService.overview());
      toast.success(result.message || `Clocked in at ${now.toTimeString().slice(0, 5)}. Have a productive day.`, 'Clocked in');
    } else {
      const now = new Date();
      const mins = Math.max(1, Math.round((now - clockInTime) / 60000));
      const hours = Number((mins / 60).toFixed(1));
      const result = await clockOutAction.run();
      if (!result) return;
      setClockedIn(false);
      setClockInTime(null);
      setData(await attendanceService.overview());
      toast.success(result.message || `Clocked out at ${now.toTimeString().slice(0, 5)} · ${hours}h recorded.`, 'Clocked out');
    }
  };

  const manualAction = useAction((payload) => attendanceService.recordManual(payload));

  const submitManual = async () => {
    if (!manual.employee) return toast.warning('Select the employee whose attendance you are adding.');
    const [h1, m1] = manual.checkIn.split(':').map(Number);
    const [h2, m2] = manual.checkOut.split(':').map(Number);
    const hours = Math.max(0, Number(((h2 * 60 + m2 - (h1 * 60 + m1)) / 60).toFixed(1)));
    const person = (directory || []).find((e) => e.id === manual.employee);
    await manualAction.run({ ...manual, hours });
    setData((prev) => ({
      ...prev,
      records: [
        {
          id: `manual-${Date.now()}`,
          employeeId: person?.employeeId || 'MANUAL',
          name: person?.name || 'Unknown',
          department: person?.department || '—',
          date: manual.date,
          checkIn: manual.checkIn,
          checkOut: manual.checkOut,
          hours,
          status: hours > 0 ? 'Present' : 'Absent',
          note: manual.note,
        },
        ...prev.records,
      ],
    }));
    toast.success(`Manual attendance for ${person?.name || 'the employee'} was added and flagged for review.`, 'Entry recorded');
    setManualOpen(false);
    setManual({ ...manual, employee: '', note: '' });
  };

  const handleExport = () => {
    if (!filtered.length) return toast.warning('Nothing to export with the current filters.');
    exportToCsv(`attendance-${new Date().toISOString().slice(0, 10)}`, filtered, [
      ['Employee', 'name'], ['Employee ID', 'employeeId'], ['Department', 'department'],
      ['Date', 'date'], ['Check in', 'checkIn'], ['Check out', 'checkOut'], ['Hours', 'hours'], ['Status', 'status'],
    ]);
    toast.success(`${filtered.length} attendance rows exported.`);
  };

  const clockElapsed = (() => {
    if (!clockedIn || !clockInTime) return null;
    const mins = Math.max(0, Math.floor((Date.now() - clockInTime.getTime()) / 60000));
    return `${Math.floor(mins / 60)}h ${mins % 60}m`;
  })();

  if (loading) return <Loader label="Loading attendance…" />;
  if (error) return <ErrorState description={error} onRetry={reload} />;

  const deptOptions = [...new Set(records.map((r) => r.department).filter((d) => d && d !== '—'))];

  return (
    <div>
      <PageHeader
        title="Attendance"
        description="Track who is in, who is late and who is out — with a verifiable clock-in trail."
        actions={
          <>
            {canManual && <Button variant="outline" icon={PenLine} onClick={() => setManualOpen(true)}>Manual entry</Button>}
            <Button icon={Download} onClick={handleExport}>Export</Button>
          </>
        }
      />

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Present today" value={summary.present ?? 0} hint={`of ${summary.expected ?? 0} expected`} icon={UserCheck} tone="success" />
        <StatCard label="Late arrivals" value={summary.late ?? 0} hint="Clock-in after 08:30" icon={Clock3} tone="warning" />
        <StatCard label="Absent" value={summary.absent ?? 0} hint="No check-in recorded" icon={UserX} tone="danger" />
        <StatCard label="Average hours" value={`${summary.avgHours ?? 0}h`} hint="Per employee today" icon={Timer} tone="brand" />
      </div>

      {/* Clock in card */}
      <div className="mt-5 grid gap-4 lg:grid-cols-[1fr_340px]">
        <ChartCard
          title="Average arrival by hour"
          subtitle="How many people checked in during each hour today"
          action={<Badge tone="brand" dot>Live</Badge>}
        >
          {hourly.length ? (
            <TrendArea data={hourly} dataKey="checkIns" xKey="hour" color="#5B2BEF" height={230} name="Check-ins" />
          ) : (
            <p className="py-16 text-center text-[13px] text-ink-muted">No check-ins recorded yet today.</p>
          )}
        </ChartCard>

        <Card className="flex flex-col justify-between bg-gradient-to-br from-brand-deep to-[#3A1FA8] text-white ring-0">
          <div>
            <div className="flex items-center justify-between">
              <p className="text-[12px] font-semibold uppercase tracking-wider text-white/60">Today</p>
              <CalendarDays size={16} className="text-white/60" />
            </div>
            <p className="mt-1 text-[26px] font-bold leading-tight">{new Date().toLocaleDateString('en-GB', { weekday: 'long', day: 'numeric', month: 'long' })}</p>
            <p className="text-[12.5px] text-white/70">
              {clockedIn ? `Clocked in at ${clockInTime?.toTimeString().slice(0, 5)}` : 'You have not clocked in yet'}
            </p>
            <div className="mt-4 rounded-xl bg-white/10 p-3">
              <p className="text-[11px] uppercase tracking-wide text-white/60">Worked today</p>
              <p className="text-[22px] font-bold tabular-nums">{clockedIn ? clockElapsed : '—'}</p>
            </div>
          </div>
          <div className="mt-4 space-y-2">
            <Button
              fullWidth
              variant={clockedIn ? 'danger' : 'primary'}
              className={clockedIn ? '' : '!bg-white !text-brand-deep hover:!bg-white/90'}
              icon={clockedIn ? LogOut : LogIn}
              loading={!!clockAction.pending || !!clockOutAction.pending}
              onClick={handleClock}
            >
              {clockedIn ? 'Clock out' : 'Clock in now'}
            </Button>
          </div>
        </Card>
      </div>

      {/* Records */}
      <section className="card mt-5 overflow-hidden">
        <div className="border-b border-[#F0EDF8] px-4 pt-4">
          <Tabs
            active={tab}
            onChange={setTab}
            tabs={[
              { value: 'records', label: 'Daily records' },
              ...(canViewCalendar ? [{ value: 'calendar', label: 'Monthly calendar' }] : []),
              { value: 'departments', label: 'By department' },
            ]}
          />
        </div>

        {tab === 'records' && (
          <>
            <div className="flex flex-col gap-3 p-4 lg:flex-row lg:items-center">
              <SearchBar value={query} onChange={setQuery} placeholder="Search employee or department…" className="lg:max-w-sm lg:flex-1" />
              <div className="flex flex-wrap gap-2 lg:ml-auto">
                <FilterDropdown label="Status" options={['Present', 'Late', 'Absent', 'On Leave']} value={status} onChange={setStatus} allLabel="All statuses" />
                <FilterDropdown label="Department" options={deptOptions} value={department} onChange={setDepartment} allLabel="All departments" />
              </div>
            </div>
            <DataTable
              pageSize={8}
              rows={filtered}
              rowKey={(r) => r.id}
              emptyTitle="No attendance records match"
              emptyDescription={canManual ? 'Try clearing the filters or add a manual entry.' : 'Try clearing the filters.'}
              emptyAction={canManual ? { label: 'Add manual entry', onClick: () => setManualOpen(true) } : undefined}
              columns={[
                {
                  key: 'name',
                  header: 'Employee',
                  sortable: true,
                  sortValue: (r) => r.name,
                  render: (r) => (
                    <div className="flex items-center gap-2.5">
                      <Avatar name={r.name} size="xs" />
                      <div className="min-w-0">
                        <p className="truncate text-[13px] font-semibold text-ink">{r.name}</p>
                        <p className="truncate text-[11px] text-ink-muted">{r.employeeId}</p>
                      </div>
                    </div>
                  ),
                },
                { key: 'department', header: 'Department', sortable: true },
                { key: 'date', header: 'Date', render: (r) => dateShort(r.date), sortable: true },
                { key: 'checkIn', header: 'In', render: (r) => <span className="tabular-nums">{r.checkIn}</span> },
                { key: 'checkOut', header: 'Out', render: (r) => <span className="tabular-nums">{r.checkOut}</span> },
                { key: 'hours', header: 'Hours', sortable: true, render: (r) => <span className="tabular-nums font-medium">{r.hours}h</span> },
                { key: 'status', header: 'Status', render: (r) => <StatusBadge status={r.status} /> },
              ]}
            />
          </>
        )}

        {tab === 'calendar' && calendarData && <AttendanceCalendar data={calendarData} />}

        {tab === 'departments' && (
          <div className="grid gap-4 p-5 sm:grid-cols-2 xl:grid-cols-3">
            {departments.map((d) => (
              <div key={d.name} className="rounded-xl border border-[#ECE9F6] p-4">
                <div className="flex items-baseline justify-between">
                  <p className="text-[13px] font-semibold text-ink">{d.name}</p>
                  <Badge tone={d.rate >= 95 ? 'success' : d.rate >= 88 ? 'warning' : 'danger'}>{d.rate}%</Badge>
                </div>
                <p className="mt-1 text-[11.5px] text-ink-muted">{d.present} present · {d.absent} absent · {d.late} late</p>
                <div className="mt-3 h-1.5 overflow-hidden rounded-full bg-[#F1EFF8]">
                  <div className={cn('h-full rounded-full', d.rate >= 95 ? 'bg-success' : d.rate >= 88 ? 'bg-warning' : 'bg-danger')} style={{ width: `${d.rate}%` }} />
                </div>
              </div>
            ))}
          </div>
        )}
      </section>

      {/* Manual entry modal */}
      <Modal
        open={manualOpen}
        onClose={() => setManualOpen(false)}
        title="Manual attendance entry"
        subtitle="For forgotten check-ins, field staff and corrections"
        footer={
          <>
            <Button variant="outline" onClick={() => setManualOpen(false)}>Cancel</Button>
            <Button icon={PenLine} loading={!!manualAction.pending} onClick={submitManual}>Save entry</Button>
          </>
        }
      >
        <div className="space-y-4">
          <div>
            <label className="mb-1.5 block text-[12.5px] font-semibold text-ink">Employee</label>
            <select
              value={manual.employee}
              onChange={(e) => setManual({ ...manual, employee: e.target.value })}
              className="field"
            >
              <option value="">Select an employee…</option>
              {(directory || []).map((e) => (
                <option key={e.id} value={e.id}>{e.name} · {e.employeeId}</option>
              ))}
            </select>
          </div>
          <Input label="Date" type="date" value={manual.date} onChange={(e) => setManual({ ...manual, date: e.target.value })} />
          <div className="grid grid-cols-2 gap-3">
            <Input label="Check in" type="time" value={manual.checkIn} onChange={(e) => setManual({ ...manual, checkIn: e.target.value })} />
            <Input label="Check out" type="time" value={manual.checkOut} onChange={(e) => setManual({ ...manual, checkOut: e.target.value })} />
          </div>
          <div>
            <label className="mb-1.5 block text-[12.5px] font-semibold text-ink">Reason (optional)</label>
            <textarea
              rows={2}
              value={manual.note}
              onChange={(e) => setManual({ ...manual, note: e.target.value })}
              placeholder="Client visit, biometric failure…"
              className="field resize-none"
            />
          </div>
          <p className="rounded-lg bg-warning/[0.07] px-3 py-2 text-[11.5px] leading-relaxed text-[#8A5A05]">
            Manual entries are flagged for manager review so payroll cannot be changed silently.
          </p>
        </div>
      </Modal>
    </div>
  );
}

function AttendanceCalendar({ data }) {
  const first = new Date(data.year, data.month - 1, 1);
  const firstDay = first.getDay();
  const days = data.days || [];
  const counts = days.reduce((acc, day) => {
    acc.present += day.present || 0; acc.late += day.late || 0; acc.leave += day.onLeave || 0;
    return acc;
  }, { present: 0, late: 0, leave: 0 });
  const styles = { present: 'bg-success/12 text-success ring-success/20', late: 'bg-warning/15 text-[#B45309] ring-warning/25', leave: 'bg-info/10 text-info ring-info/20', weekend: 'bg-[#F7F6FB] text-ink-muted/50 ring-transparent', empty: 'bg-white text-ink-muted/60 ring-[#F1EFF8]' };
  return (
    <div className="p-5">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <div>
          <h4 className="text-[14px] font-semibold text-ink">
            {data.label}
          </h4>
          <p className="text-[12px] text-ink-muted">Your personal attendance for the month</p>
        </div>
        <div className="flex flex-wrap gap-3 text-[11.5px] text-ink-muted">
          <span className="flex items-center gap-1.5"><span className="h-2.5 w-2.5 rounded-sm bg-success/50" /> {counts.present} present</span>
          <span className="flex items-center gap-1.5"><span className="h-2.5 w-2.5 rounded-sm bg-warning/60" /> {counts.late} late</span>
          <span className="flex items-center gap-1.5"><span className="h-2.5 w-2.5 rounded-sm bg-info/40" /> {counts.leave} leave</span>
        </div>
      </div>

      <div className="grid grid-cols-7 gap-1.5 text-center">
        {['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].map((d) => (
          <div key={d} className="pb-1 text-[11px] font-semibold uppercase tracking-wide text-ink-muted">{d}</div>
        ))}
        {Array.from({ length: firstDay }).map((_, i) => <div key={`pad-${i}`} />)}
        {days.map((day) => {
          const s = day.late ? 'late' : day.present ? 'present' : day.onLeave ? 'leave' : day.isWeekend ? 'weekend' : 'empty';
          return (
            <div
              key={day.date}
              title={`${day.date}: ${day.present} present, ${day.late} late, ${day.absent} absent, ${day.onLeave} on leave`}
              className={cn(
                'relative grid aspect-square place-items-center rounded-lg text-[12.5px] font-semibold ring-1 ring-inset transition hover:scale-[1.04]',
                styles[s],
              )}
            >
              {day.day}
            </div>
          );
        })}
      </div>
      <p className="mt-4 text-[11.5px] text-ink-muted">
        Calendar counts come from recorded attendance for the selected month.
      </p>
    </div>
  );
}
