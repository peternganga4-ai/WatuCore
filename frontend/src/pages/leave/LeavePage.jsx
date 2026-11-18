import { useMemo, useState } from 'react';
import {
  CalendarPlus, Check, X, CalendarDays, Clock3, CheckCircle2, Send, Download, Info,
} from 'lucide-react';
import PageHeader from '../../components/layout/PageHeader';
import StatCard from '../../components/common/StatCard';
import ChartCard from '../../components/charts/ChartCard';
import Card from '../../components/common/Card';
import Button from '../../components/common/Button';
import Badge, { StatusBadge } from '../../components/common/Badge';
import Avatar from '../../components/common/Avatar';
import Modal from '../../components/common/Modal';
import Tabs from '../../components/common/Tabs';
import SearchBar from '../../components/tables/SearchBar';
import FilterDropdown from '../../components/tables/FilterDropdown';
import DataTable from '../../components/tables/DataTable';
import ErrorState from '../../components/common/ErrorState';
import { Loader } from '../../components/common/Spinner';
import { Input, Select, Textarea } from '../../components/common/Input';
import { GroupedBar, Donut } from '../../components/charts';
import useAsync, { useAction } from '../../hooks/useAsync';
import { leaveService } from '../../services/leave';
import { dateShort, dateLong } from '../../utils/format';
import { exportToCsv } from '../../utils/export';
import { useUI } from '../../context/UIContext';
import { useAuth } from '../../context/AuthContext';
import cn from '../../utils/cn';

export default function LeavePage() {
  const { toast } = useUI();
  const { role, user } = useAuth();
  const canApprove = ['hr_manager', 'company_admin', 'dept_manager'].includes(role);

  const [tab, setTab] = useState('all');
  const [query, setQuery] = useState('');
  const [typeFilter, setTypeFilter] = useState('All');
  const [applyOpen, setApplyOpen] = useState(false);
  const [decision, setDecision] = useState(null); // { request, action }
  const [comment, setComment] = useState('');
  const [form, setForm] = useState({ type: '', start: '', end: '', reason: '', handover: '' });

  const { data, loading, error, reload, setData } = useAsync(async () => {
    const [requests, types, balances, usage] = await Promise.all([
      leaveService.list({ scope: role === 'employee' ? 'mine' : role === 'dept_manager' ? 'team' : 'all' }),
      leaveService.types(),
      leaveService.balances(),
      leaveService.usage(),
    ]);
    return { requests, types, balances, usage };
  }, []);

  const applyAction = useAction((payload) => leaveService.apply(payload));
  const decideAction = useAction((payload) => leaveService.decide(payload.id, payload.status, payload.comment));

  const requests = data?.requests || [];
  const types = data?.types || [];
  const balances = data?.balances || [];
  const usage = data?.usage || [];

  const stats = useMemo(() => ({
    pending: requests.filter((r) => r.status === 'Pending').length,
    approved: requests.filter((r) => r.status === 'Approved').length,
    rejected: requests.filter((r) => r.status === 'Rejected').length,
    days: requests.filter((r) => r.status === 'Approved').reduce((a, r) => a + (r.days || 0), 0),
  }), [requests]);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return requests.filter((r) => {
      const matchTab = tab === 'all' || tab === 'mine'
        ? tab === 'all' || r.name === user?.name
        : r.status.toLowerCase() === tab;
      const matchQ = !q || r.name.toLowerCase().includes(q) || r.department.toLowerCase().includes(q) || r.reason.toLowerCase().includes(q);
      const matchT = typeFilter === 'All' || r.type === typeFilter;
      return matchTab && matchQ && matchT;
    });
  }, [requests, tab, query, typeFilter, user]);

  const daysBetween = (a, b) => {
    if (!a || !b) return 0;
    const diff = Math.round((new Date(b) - new Date(a)) / 86400000) + 1;
    return diff > 0 ? diff : 0;
  };

  const submitApply = async () => {
    if (!form.type) return toast.warning('Choose a leave type.');
    if (!form.start || !form.end) return toast.warning('Pick both a start and an end date.');
    if (new Date(form.end) < new Date(form.start)) return toast.warning('The end date cannot be before the start date.');
    const days = daysBetween(form.start, form.end);
    const typeMeta = types.find((t) => t.name === form.type);

    await applyAction.run({ ...form, days });
    setData((prev) => ({
      ...prev,
      requests: [
        {
          id: `lv-new-${Date.now()}`,
          employeeId: user?.employeeId || 'STG-0000',
          name: user?.name || 'You',
          department: user?.department || 'Human Resources',
          type: form.type,
          start: form.start,
          end: form.end,
          days,
          reason: form.reason || '—',
          status: 'Pending',
          appliedOn: new Date().toISOString().slice(0, 10),
          approver: 'Pending assignment',
        },
        ...prev.requests,
      ],
    }));
    toast.success(`${days} day${days === 1 ? '' : 's'} of ${form.type.toLowerCase()} leave submitted for approval.`, 'Request sent');
    setApplyOpen(false);
    setForm({ type: '', start: '', end: '', reason: '', handover: '' });
    if (typeMeta?.noticeDays && daysBetween(new Date().toISOString().slice(0, 10), form.start) < typeMeta.noticeDays) {
      toast.info(`${typeMeta.name} leave normally needs ${typeMeta.noticeDays} days notice — your manager may follow up.`);
    }
  };

  const submitDecision = async () => {
    if (!decision) return;
    const status = decision.action === 'approve' ? 'Approved' : 'Rejected';
    await decideAction.run({ id: decision.request.id, status, comment });
    setData((prev) => ({
      ...prev,
      requests: prev.requests.map((r) => (r.id === decision.request.id ? { ...r, status } : r)),
    }));
    toast.success(
      `${decision.request.name.split(' ')[0]}'s request was ${status.toLowerCase()}.`,
      status === 'Approved' ? 'Leave approved' : 'Leave rejected'
    );
    setDecision(null);
    setComment('');
  };

  const exportRows = () => {
    if (!filtered.length) return toast.warning('Nothing to export with the current filters.');
    exportToCsv('leave-requests', filtered, [
      ['Employee', 'name'], ['Employee ID', 'employeeId'], ['Department', 'department'], ['Type', 'type'],
      ['Start', 'start'], ['End', 'end'], ['Days', 'days'], ['Status', 'status'], ['Approver', 'approver'], ['Reason', 'reason'],
    ]);
    toast.success(`${filtered.length} leave requests exported.`);
  };

  if (loading) return <Loader label="Loading leave…" />;
  if (error) return <ErrorState description={error} onRetry={reload} />;

  const donutData = [
    { label: 'Approved', value: stats.approved, color: '#16A36A' },
    { label: 'Pending', value: stats.pending, color: '#F59E0B' },
    { label: 'Rejected', value: stats.rejected, color: '#EF4444' },
  ].filter((d) => d.value > 0);

  return (
    <div>
      <PageHeader
        title="Leave management"
        description="Balances, pending approvals and every request in one trail that payroll can trust."
        actions={
          <>
            <Button variant="outline" icon={Download} onClick={exportRows}>Export</Button>
            <Button icon={CalendarPlus} onClick={() => setApplyOpen(true)}>Apply for leave</Button>
          </>
        }
      />

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Pending approval" value={stats.pending} hint="Waiting on a manager" icon={Clock3} tone="warning" />
        <StatCard label="Approved this cycle" value={stats.approved} hint="Requests cleared" icon={CheckCircle2} tone="success" />
        <StatCard label="Rejected" value={stats.rejected} hint="Declined requests" icon={X} tone="danger" />
        <StatCard label="Days taken" value={stats.days} hint="Approved leave days" icon={CalendarDays} tone="brand" />
      </div>

      <div className="mt-5 grid gap-4 lg:grid-cols-3">
        <Card header={{ title: 'My leave balances', subtitle: 'Days remaining this year' }} className="lg:col-span-2">
          <div className="grid gap-3 sm:grid-cols-2">
            {balances.map((b) => {
              const left = Math.max(0, b.entitled - b.taken);
              const pct = Math.round((b.taken / b.entitled) * 100);
              return (
                <div key={b.type} className="rounded-xl border border-[#ECE9F6] p-3.5">
                  <div className="flex items-baseline justify-between gap-2">
                    <p className="text-[12.5px] font-semibold text-ink">{b.type} leave</p>
                    <p className="text-[11.5px] text-ink-muted">
                      <span className="text-[15px] font-bold text-ink">{left}</span> / {b.entitled} days left
                    </p>
                  </div>
                  <div className="mt-2.5 h-1.5 overflow-hidden rounded-full bg-[#F1EFF8]">
                    <div className="h-full rounded-full" style={{ width: `${pct}%`, background: b.color }} />
                  </div>
                  <p className="mt-1.5 text-[11px] text-ink-muted">{b.taken} taken · {pct}% used</p>
                </div>
              );
            })}
          </div>
          <p className="mt-3 flex items-start gap-1.5 text-[11.5px] leading-relaxed text-ink-muted">
            <Info size={13} className="mt-0.5 shrink-0" />
            Entitlements follow company policy and Kenyan statutory minimums; the backend recalculates them each leave year.
          </p>
        </Card>

        <ChartCard title="Request outcomes" subtitle="All requests on file">
          <Donut data={donutData} height={190} innerRadius={54} outerRadius={78} />
          <p className="mt-1 text-center text-[12px] text-ink-muted">{requests.length} requests in total</p>
        </ChartCard>
      </div>

      <Card className="mt-4" header={{ title: 'Leave usage by month', subtitle: 'Approved vs pending vs rejected' }}>
        <GroupedBar
          data={usage}
          xKey="label"
          keys={[
            { key: 'approved', label: 'Approved', color: '#16A36A' },
            { key: 'pending', label: 'Pending', color: '#F59E0B' },
            { key: 'rejected', label: 'Rejected', color: '#EF4444' },
          ]}
          height={240}
        />
      </Card>

      {/* Requests table */}
      <section className="card mt-4 overflow-hidden">
        <div className="border-b border-[#F0EDF8] px-4 pt-4">
          <Tabs
            active={tab}
            onChange={setTab}
            tabs={[
              { value: 'all', label: 'All requests', count: requests.length },
              { value: 'mine', label: 'My requests' },
              { value: 'pending', label: 'Pending', count: stats.pending },
              { value: 'approved', label: 'Approved', count: stats.approved },
              { value: 'rejected', label: 'Rejected', count: stats.rejected },
              { value: 'types', label: 'Leave types' },
            ]}
          />
        </div>

        {tab === 'types' ? (
          <div className="p-4">
            <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
              {types.map((t) => (
                <div key={t.id} className="rounded-xl border border-[#ECE9F6] p-4">
                  <div className="flex items-center justify-between gap-2">
                    <p className="flex items-center gap-2 text-[13px] font-semibold text-ink">
                      <span className="h-2.5 w-2.5 rounded-full" style={{ background: t.color }} />
                      {t.name}
                    </p>
                    <Badge tone={t.paid ? 'success' : 'neutral'}>{t.paid ? 'Paid' : 'Unpaid'}</Badge>
                  </div>
                  <dl className="mt-3 space-y-1.5 text-[12px]">
                    <div className="flex justify-between"><dt className="text-ink-muted">Entitlement</dt><dd className="font-medium text-ink">{t.entitlement} days</dd></div>
                    <div className="flex justify-between"><dt className="text-ink-muted">Carry over</dt><dd className="font-medium text-ink">{t.carryOver ? 'Allowed' : 'Not allowed'}</dd></div>
                    <div className="flex justify-between"><dt className="text-ink-muted">Notice period</dt><dd className="font-medium text-ink">{t.noticeDays ? `${t.noticeDays} days` : 'None'}</dd></div>
                  </dl>
                </div>
              ))}
            </div>
          </div>
        ) : (
          <>
            <div className="flex flex-col gap-3 p-4 lg:flex-row lg:items-center">
              <SearchBar value={query} onChange={setQuery} placeholder="Search employee, department or reason…" className="lg:max-w-sm lg:flex-1" />
              <div className="flex flex-wrap gap-2 lg:ml-auto">
                <FilterDropdown label="Leave type" options={types.map((t) => t.name)} value={typeFilter} onChange={setTypeFilter} allLabel="All types" />
              </div>
            </div>
            <DataTable
              pageSize={8}
              rows={filtered}
              rowKey={(r) => r.id}
              emptyTitle="No leave requests here"
              emptyDescription={tab === 'mine' ? 'You have no leave requests yet — apply when you are ready.' : 'Nothing matches these filters.'}
              emptyAction={{ label: 'Apply for leave', onClick: () => setApplyOpen(true) }}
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
                        <p className="truncate text-[11px] text-ink-muted">{r.department}</p>
                      </div>
                    </div>
                  ),
                },
                { key: 'type', header: 'Type', sortable: true, render: (r) => {
                  const meta = types.find((t) => t.name === r.type);
                  return (
                    <span className="inline-flex items-center gap-1.5 text-[12.5px]">
                      <span className="h-2 w-2 rounded-full" style={{ background: meta?.color || '#B4B1C9' }} />
                      {r.type}
                    </span>
                  );
                } },
                {
                  key: 'start',
                  header: 'Period',
                  sortable: true,
                  render: (r) => (
                    <span className="whitespace-nowrap text-[12.5px]">
                      {dateShort(r.start)} <span className="text-ink-muted">→</span> {dateShort(r.end)}
                    </span>
                  ),
                },
                { key: 'days', header: 'Days', sortable: true, render: (r) => <span className="font-semibold">{r.days}</span> },
                { key: 'reason', header: 'Reason', className: 'max-w-[200px]', render: (r) => <span className="line-clamp-1 text-[12.5px] text-ink-muted">{r.reason}</span> },
                { key: 'status', header: 'Status', render: (r) => <StatusBadge status={r.status} /> },
                {
                  key: 'actions',
                  header: '',
                  align: 'right',
                  render: (r) =>
                    canApprove && r.status === 'Pending' ? (
                      <div className="flex justify-end gap-1.5">
                        <button
                          onClick={() => setDecision({ request: r, action: 'approve' })}
                          className="grid h-8 w-8 place-items-center rounded-lg bg-success/10 text-success transition hover:bg-success hover:text-white"
                          title="Approve"
                        >
                          <Check size={15} />
                        </button>
                        <button
                          onClick={() => setDecision({ request: r, action: 'reject' })}
                          className="grid h-8 w-8 place-items-center rounded-lg bg-danger/10 text-danger transition hover:bg-danger hover:text-white"
                          title="Reject"
                        >
                          <X size={15} />
                        </button>
                      </div>
                    ) : (
                      <span className="text-[11.5px] text-ink-muted">{r.approver}</span>
                    ),
                },
              ]}
            />
          </>
        )}
      </section>

      {/* Apply modal */}
      <Modal
        open={applyOpen}
        onClose={() => setApplyOpen(false)}
        title="Apply for leave"
        subtitle="Your manager and HR are notified as soon as you submit"
        footer={
          <>
            <Button variant="outline" onClick={() => setApplyOpen(false)}>Cancel</Button>
            <Button icon={Send} loading={!!applyAction.pending} onClick={submitApply}>Submit request</Button>
          </>
        }
      >
        <div className="space-y-4">
          <Select
            label="Leave type"
            required
            placeholder="Select leave type"
            options={types.map((t) => t.name)}
            value={form.type}
            onChange={(e) => setForm({ ...form, type: e.target.value })}
          />
          <div className="grid grid-cols-2 gap-3">
            <Input label="Start date" type="date" required value={form.start} onChange={(e) => setForm({ ...form, start: e.target.value })} />
            <Input label="End date" type="date" required value={form.end} onChange={(e) => setForm({ ...form, end: e.target.value })} />
          </div>
          <div className="flex items-center justify-between rounded-xl bg-brand-pale px-4 py-3">
            <span className="text-[12.5px] font-medium text-brand-deep">Total working days requested</span>
            <span className="text-[16px] font-bold text-brand-deep">{daysBetween(form.start, form.end)}</span>
          </div>
          <Textarea
            label="Reason"
            rows={3}
            placeholder="Give your manager the context they need to decide quickly."
            value={form.reason}
            onChange={(e) => setForm({ ...form, reason: e.target.value })}
          />
          <Input
            label="Handover notes (optional)"
            placeholder="Who covers your work while you are away?"
            value={form.handover}
            onChange={(e) => setForm({ ...form, handover: e.target.value })}
          />
          <p className="flex items-start gap-1.5 text-[11.5px] leading-relaxed text-ink-muted">
            <Info size={13} className="mt-0.5 shrink-0" />
            Requests are checked against your remaining balance and the notice period for that leave type.
          </p>
        </div>
      </Modal>

      {/* Decision modal */}
      <Modal
        open={!!decision}
        onClose={() => setDecision(null)}
        title={decision?.action === 'approve' ? 'Approve leave request' : 'Reject leave request'}
        subtitle={decision ? `${decision.request.name} · ${decision.request.type} leave` : ''}
        footer={
          <>
            <Button variant="outline" onClick={() => setDecision(null)}>Cancel</Button>
            <Button
              variant={decision?.action === 'approve' ? 'success' : 'danger'}
              icon={decision?.action === 'approve' ? Check : X}
              loading={!!decideAction.pending}
              onClick={submitDecision}
            >
              {decision?.action === 'approve' ? 'Approve' : 'Reject'}
            </Button>
          </>
        }
      >
        {decision && (
          <div className="space-y-4">
            <div className="rounded-xl border border-[#ECE9F6] p-4">
              <div className="flex items-center gap-3">
                <Avatar name={decision.request.name} />
                <div>
                  <p className="text-[13.5px] font-semibold text-ink">{decision.request.name}</p>
                  <p className="text-[11.5px] text-ink-muted">{decision.request.employeeId} · {decision.request.department}</p>
                </div>
              </div>
              <dl className="mt-3 grid grid-cols-2 gap-2 text-[12px]">
                <div><dt className="text-ink-muted">Type</dt><dd className="font-medium text-ink">{decision.request.type}</dd></div>
                <div><dt className="text-ink-muted">Days</dt><dd className="font-medium text-ink">{decision.request.days}</dd></div>
                <div className="col-span-2"><dt className="text-ink-muted">Period</dt><dd className="font-medium text-ink">{dateLong(decision.request.start)} → {dateLong(decision.request.end)}</dd></div>
              </dl>
              <p className="mt-3 border-t border-[#F0EDF8] pt-2.5 text-[12.5px] leading-relaxed text-ink-muted">{decision.request.reason}</p>
            </div>
            <Textarea
              label={decision.action === 'approve' ? 'Note to employee (optional)' : 'Reason for rejection'}
              rows={3}
              placeholder={decision.action === 'approve' ? 'Enjoy the break!' : 'Explain the decision so it can be discussed.'}
              value={comment}
              onChange={(e) => setComment(e.target.value)}
            />
          </div>
        )}
      </Modal>
    </div>
  );
}
