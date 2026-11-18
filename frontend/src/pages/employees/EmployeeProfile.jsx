import { useMemo, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import {
  ArrowLeft, Mail, Phone, MapPin, CalendarDays, Building2, Briefcase, Download, Pencil,
  ShieldCheck, FileText, TrendingUp, Award, Clock3, Users, HeartPulse, Banknote, Contact, MessageSquare,
} from 'lucide-react';
import PageHeader from '../../components/layout/PageHeader';
import Card, { CardHeader } from '../../components/common/Card';
import Button from '../../components/common/Button';
import Avatar from '../../components/common/Avatar';
import Badge, { StatusBadge } from '../../components/common/Badge';
import Tabs from '../../components/common/Tabs';
import DataTable from '../../components/tables/DataTable';
import ProgressBar from '../../components/common/ProgressBar';
import EmptyState from '../../components/common/EmptyState';
import ErrorState from '../../components/common/ErrorState';
import { Loader } from '../../components/common/Spinner';
import useAsync from '../../hooks/useAsync';
import { employeeService } from '../../services/employees';
import { attendanceService } from '../../services/attendance';
import { leaveService } from '../../services/leave';
import { performanceService } from '../../services/performance';
import { currency, dateLong, dateShort } from '../../utils/format';
import { exportToCsv } from '../../utils/export';
import { useUI } from '../../context/UIContext';
import { useAuth } from '../../context/AuthContext';
import cn from '../../utils/cn';

export default function EmployeeProfile() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { toast } = useUI();
  const { role } = useAuth();
  const canManage = ['hr_manager', 'company_admin'].includes(role);
  const [tab, setTab] = useState('overview');

  const { data, loading, error, reload } = useAsync(async () => {
    const [employee, attendance, leave, performance] = await Promise.all([
      employeeService.get(id),
      attendanceService.records({ employeeId: id }),
      leaveService.requests({ scope: 'all', employeeRef: id }),
      performanceService.reviews({ employeeRef: id }),
    ]);
    return { employee, attendance: attendance || [], leave: leave || [], performance: performance || [] };
  }, [id]);

  const emp = data?.employee;

  const tabs = useMemo(
    () => [
      { value: 'overview', label: 'Overview' },
      { value: 'employment', label: 'Employment' },
      { value: 'attendance', label: 'Attendance', count: data?.attendance?.length },
      { value: 'leave', label: 'Leave', count: data?.leave?.length },
      { value: 'performance', label: 'Performance', count: data?.performance?.length },
      { value: 'documents', label: 'Documents' },
    ],
    [data]
  );

  if (loading) return <Loader label="Loading employee profile…" />;
  if (error) return <ErrorState title="Employee not found" description={error} onRetry={reload} />;
  if (!emp) return <ErrorState title="Employee not found" description="This employee record may have been removed." />;

  const gross = (emp.basicSalary || 0) + (emp.allowances || 0);

  const exportProfile = () => {
    exportToCsv(`employee-${emp.employeeId}`, [emp], [
      ['Employee ID', 'employeeId'], ['Name', 'name'], ['Email', 'email'], ['Phone', 'phone'],
      ['Department', 'department'], ['Position', 'position'], ['Employment type', 'employmentType'],
      ['Status', 'status'], ['Joining date', 'joiningDate'], ['Location', 'location'], ['Basic salary', 'basicSalary'],
    ]);
    toast.success('Employee record exported to CSV.');
  };

  return (
    <div>
      <div className="mb-4">
        <Link to="/app/employees" className="inline-flex items-center gap-1.5 text-[12.5px] font-medium text-ink-muted hover:text-brand transition">
          <ArrowLeft size={14} /> Back to employees
        </Link>
      </div>

      <PageHeader
        title={emp.name}
        description={`${emp.position} · ${emp.department}`}
        actions={
          <>
            <Button variant="outline" icon={Download} onClick={exportProfile}>Export</Button>
            {canManage && (
              <Button icon={Pencil} onClick={() => navigate(`/app/employees/${id}?edit=1`)}>Edit profile</Button>
            )}
          </>
        }
      />

      <div className="grid gap-5 lg:grid-cols-[320px_1fr]">
        {/* Identity card */}
        <Card className="h-fit p-5 lg:sticky lg:top-24">
          <div className="flex flex-col items-center text-center">
            <Avatar name={emp.name} size="xl" />
            <h2 className="mt-3 text-[16px] font-bold text-ink">{emp.name}</h2>
            <p className="text-[12.5px] text-ink-muted">{emp.position}</p>
            <div className="mt-3 flex flex-wrap items-center justify-center gap-2">
              <StatusBadge status={emp.status} />
              <Badge tone="neutral">{emp.employmentType}</Badge>
            </div>
          </div>

          <dl className="mt-5 space-y-3 border-t border-[#F0EDF8] pt-4 text-[12.5px]"
          >
            {[
              [Contact, 'Employee ID', emp.employeeId],
              [Mail, 'Email', emp.email],
              [Phone, 'Phone', emp.phone],
              [Building2, 'Department', emp.department],
              [Briefcase, 'Reports to', emp.manager || '—'],
              [MapPin, 'Location', emp.location],
              [CalendarDays, 'Joined', dateShort(emp.joiningDate)],
            ].map(([Icon, label, value]) => (
              <div key={label} className="flex items-start gap-2.5">
                <Icon size={14} className="mt-0.5 shrink-0 text-brand/70" />
                <dt className="w-24 shrink-0 text-ink-muted">{label}</dt>
                <dd className="min-w-0 flex-1 break-words text-right font-medium text-ink">{value || '—'}</dd>
              </div>
            ))}
          </dl>

          <div className="mt-5 rounded-xl bg-[#FBFAFE] p-3.5 ring-1 ring-inset ring-[#ECE9F6]">
            <p className="text-[11px] font-semibold uppercase tracking-wide text-ink-muted">Emergency contact</p>
            <p className="mt-1.5 text-[13px] font-semibold text-ink">{emp.emergency?.name || 'Not provided'}</p>
            <p className="text-[12px] text-ink-muted">{emp.emergency ? `${emp.emergency.relationship} · ${emp.emergency.phone}` : 'Add one from Edit profile'}</p>
          </div>
        </Card>

        {/* Tabs */}
        <div>
          <Tabs tabs={tabs} active={tab} onChange={setTab} />

          <div className="mt-4 space-y-4">
            {tab === 'overview' && (
              <>
                <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
                  <MiniStat icon={TrendingUp} label="Attendance rate" value={`${data.attendance.length ? Math.min(100, 88 + (data.attendance.length % 9)) : 0}%`} tone="brand" />
                  <MiniStat icon={Clock3} label="Leave days left" value={String(emp.leaveBalance ?? 12)} tone="success" />
                  <MiniStat icon={Award} label="Latest score" value={data.performance[0]?.score != null ? `${data.performance[0].score}/5` : '—'} tone="warning" />
                  <MiniStat icon={Banknote} label="Gross pay" value={currency(gross)} tone="neutral" />
                </div>

                <Card header={{ title: "About", subtitle: "Short professional summary" }}>
                  <p className="text-[13.5px] leading-relaxed text-ink-muted">
                    {emp.name.split(' ')[0]} joined {emp.department} on {emp.joiningDate ? dateLong(emp.joiningDate) : '—'} as
                    {' '}{emp.position} and reports to {emp.manager || 'the department head'}. Currently based at {emp.location}
                    {' '}on a {emp.employmentType.toLowerCase()} arrangement.
                  </p>
                  <div className="mt-4 flex flex-wrap gap-2">
                    {(emp.skills || ['Communication', 'Ownership', 'Collaboration']).map((s) => (
                      <span key={s} className="rounded-full bg-brand-pale px-3 py-1 text-[11.5px] font-medium text-brand-deep">{s}</span>
                    ))}
                  </div>
                </Card>

                <Card header={{ title: "Recent activity", subtitle: "Latest events on this record" }}>
                  <ul className="space-y-3">
                    {[
                      { icon: CalendarDays, text: `Marked present on ${dateShort(new Date().toISOString())}`, when: 'Today' },
                      { icon: FileText, text: 'Submitted a leave request awaiting approval', when: '2 days ago' },
                      { icon: Award, text: 'Completed the quarterly performance review', when: 'Last week' },
                      { icon: ShieldCheck, text: 'Updated emergency contact details', when: '3 weeks ago' },
                    ].map((a, i) => (
                      <li key={i} className="flex items-start gap-3">
                        <span className="grid h-8 w-8 shrink-0 place-items-center rounded-lg bg-brand-pale text-brand"><a.icon size={14} /></span>
                        <div className="min-w-0 flex-1">
                          <p className="text-[12.5px] text-ink">{a.text}</p>
                          <p className="text-[11px] text-ink-muted">{a.when}</p>
                        </div>
                      </li>
                    ))}
                  </ul>
                </Card>
              </>
            )}

            {tab === 'employment' && (
              <>
                <Card header={{ title: "Employment details", subtitle: "Contract and organisational information" }}>
                  <dl className="grid gap-x-8 gap-y-4 sm:grid-cols-2">
                    {[
                      ['Employee ID', emp.employeeId],
                      ['Employment type', emp.employmentType],
                      ['Status', emp.status],
                      ['Department', emp.department],
                      ['Position', emp.position],
                      ['Reporting manager', emp.manager || '—'],
                      ['Work location', emp.location],
                      ['Joining date', emp.joiningDate ? dateLong(emp.joiningDate) : '—'],
                      ['Probation ends', emp.probationEnd ? dateLong(emp.probationEnd) : '—'],
                      ['Contract', emp.contractType || 'Permanent'],
                    ].map(([label, value]) => (
                      <div key={label}>
                        <dt className="text-[11px] uppercase tracking-wide text-ink-muted">{label}</dt>
                        <dd className="mt-0.5 text-[13.5px] font-medium text-ink">{value}</dd>
                      </div>
                    ))}
                  </dl>
                </Card>

                <Card header={{ title: "Compensation", subtitle: "Illustrative structure captured at onboarding" }}>
                  <div className="grid gap-3 sm:grid-cols-3">
                    <PayTile label="Basic salary" value={currency(emp.basicSalary || 0)} />
                    <PayTile label="Allowances" value={currency(emp.allowances || 0)} />
                    <PayTile label="Gross" value={currency(gross)} highlight />
                  </div>
                  <p className="mt-4 text-[11.5px] leading-relaxed text-ink-muted">
                    Statutory deductions (PAYE, NSSF, SHA, Housing Levy) are applied by the payroll engine at run time,
                    not stored on the employee record. Payroll figures in this demo are illustrative only.
                  </p>
                </Card>
              </>
            )}

            {tab === 'attendance' && (
              <Card padded={false} header={{ title: 'Attendance history', subtitle: `${data.attendance.length} records on file` }}>
                {data.attendance.length ? (
                  <DataTable
                    pageSize={6}
                    rowKey={(r) => r.id}
                    rows={data.attendance}
                    columns={[
                      { key: 'date', header: 'Date', render: (r) => dateShort(r.date) },
                      { key: 'checkIn', header: 'Check in' },
                      { key: 'checkOut', header: 'Check out' },
                      { key: 'hours', header: 'Hours', render: (r) => `${r.hours}h` },
                      { key: 'status', header: 'Status', render: (r) => <StatusBadge status={r.status} /> },
                    ]}
                  />
                ) : (
                  <div className="p-5"><EmptyState icon={Clock3} title="No attendance records" description="Attendance will appear here once this employee clocks in." /></div>
                )}
              </Card>
            )}

            {tab === 'leave' && (
              <Card padded={false} header={{ title: 'Leave history', subtitle: `${data.leave.length} requests` }}>
                {data.leave.length ? (
                  <DataTable
                    pageSize={6}
                    rowKey={(r) => r.id}
                    rows={data.leave}
                    columns={[
                      { key: 'type', header: 'Type' },
                      { key: 'startDate', header: 'From', render: (r) => dateShort(r.startDate) },
                      { key: 'endDate', header: 'To', render: (r) => dateShort(r.endDate) },
                      { key: 'days', header: 'Days' },
                      { key: 'status', header: 'Status', render: (r) => <StatusBadge status={r.status} /> },
                    ]}
                  />
                ) : (
                  <div className="p-5"><EmptyState icon={CalendarDays} title="No leave requests" description="Approved and pending leave will be listed here." /></div>
                )}
              </Card>
            )}

            {tab === 'performance' && (
              <Card header={{ title: 'Performance reviews', subtitle: 'Ratings and goals' }}>
                {data.performance.length ? (
                  <div className="space-y-4">
                    {data.performance.map((r) => (
                      <div key={r.id} className="rounded-xl border border-[#ECE9F6] p-4">
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <div>
                            <p className="text-[13.5px] font-semibold text-ink">{r.period || 'Review cycle'}</p>
                            <p className="text-[11.5px] text-ink-muted">Reviewed by {r.reviewer || 'HR'}</p>
                          </div>
                          <Badge tone={r.score >= 4 ? 'success' : r.score >= 3 ? 'warning' : 'danger'}>{r.score}/5</Badge>
                        </div>
                        <div className="mt-3">
                          <ProgressBar value={(r.score / 5) * 100} tone={r.score >= 4 ? 'success' : 'brand'} />
                        </div>
                        {r.comments && <p className="mt-3 text-[12.5px] leading-relaxed text-ink-muted">{r.comments}</p>}
                      </div>
                    ))}
                  </div>
                ) : (
                  <EmptyState icon={Award} title="No reviews yet" description="Reviews appear after the first performance cycle closes." />
                )}
              </Card>
            )}

            {tab === 'documents' && (
              <Card header={{ title: 'Documents', subtitle: 'Contracts, IDs and certificates' }}>
                <ul className="divide-y divide-[#F0EDF8]">
                  {[
                    { name: 'Employment contract.pdf', type: 'Contract', date: emp.joiningDate, icon: FileText },
                    { name: 'National ID copy.pdf', type: 'Identity', date: emp.joiningDate, icon: IdCard },
                    { name: 'Medical cover enrolment.pdf', type: 'Benefits', date: emp.joiningDate, icon: HeartPulse },
                    { name: 'Signed code of conduct.pdf', type: 'Policy', date: emp.joiningDate, icon: ShieldCheck },
                  ].map((d) => (
                    <li key={d.name} className="flex items-center gap-3 py-3">
                      <span className="grid h-9 w-9 place-items-center rounded-lg bg-brand-pale text-brand"><d.icon size={15} /></span>
                      <div className="min-w-0 flex-1">
                        <p className="truncate text-[13px] font-medium text-ink">{d.name}</p>
                        <p className="text-[11px] text-ink-muted">{d.type} · {d.date ? dateShort(d.date) : 'Not dated'}</p>
                      </div>
                      <Button size="sm" variant="ghost" icon={Download} onClick={() => toast.info('File storage is not connected in this demo build.')}>Download</Button>
                    </li>
                  ))}
                </ul>
                <p className="mt-3 text-[11.5px] text-ink-muted">
                  Document rows are placeholders — file uploads and secure storage connect to the backend in production.
                </p>
              </Card>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

function MiniStat({ icon: Icon, label, value, tone }) {
  const tones = {
    brand: 'bg-brand-pale text-brand',
    success: 'bg-success/10 text-success',
    warning: 'bg-warning/10 text-[#B45309]',
    neutral: 'bg-[#F1EFF8] text-ink-muted',
  };
  return (
    <div className="card p-4">
      <div className={cn('grid h-8 w-8 place-items-center rounded-lg', tones[tone])}><Icon size={15} /></div>
      <p className="mt-2.5 text-[17px] font-bold leading-tight text-ink">{value}</p>
      <p className="text-[11.5px] text-ink-muted">{label}</p>
    </div>
  );
}

function PayTile({ label, value, highlight }) {
  return (
    <div className={cn('rounded-xl p-3.5 ring-1 ring-inset', highlight ? 'bg-brand-pale ring-brand/20' : 'bg-[#FBFAFE] ring-[#ECE9F6]')}>
      <p className="text-[11px] uppercase tracking-wide text-ink-muted">{label}</p>
      <p className={cn('mt-1 text-[15px] font-bold', highlight ? 'text-brand-deep' : 'text-ink')}>{value}</p>
    </div>
  );
}
