
import { useMemo, useState } from 'react';
import {
  PlayCircle, Download, FileText, Wallet, TrendingDown, Users, Printer, AlertTriangle, CheckCircle2, Eye,
} from 'lucide-react';
import PageHeader from '../../components/layout/PageHeader';
import StatCard from '../../components/common/StatCard';
import ChartCard from '../../components/charts/ChartCard';
import Card from '../../components/common/Card';
import Button from '../../components/common/Button';
import Badge, { StatusBadge } from '../../components/common/Badge';
import Modal from '../../components/common/Modal';
import Tabs from '../../components/common/Tabs';
import SearchBar from '../../components/tables/SearchBar';
import FilterDropdown from '../../components/tables/FilterDropdown';
import DataTable from '../../components/tables/DataTable';
import ErrorState from '../../components/common/ErrorState';
import { Loader } from '../../components/common/Spinner';
import { Input } from '../../components/common/Input';
import { Bars, GroupedBar, Donut } from '../../components/charts';
import useAsync, { useAction } from '../../hooks/useAsync';
import { payrollService } from '../../services/payroll';
import { currency, dateShort, compactNumber } from '../../utils/format';
import { exportToCsv, printDocument } from '../../utils/export';
import { useUI } from '../../context/UIContext';
import { useAuth } from '../../context/AuthContext';
import cn from '../../utils/cn';

export default function PayrollPage() {
  const { toast } = useUI();
  const { role } = useAuth();
  const canRun = ['hr_manager', 'company_admin', 'payroll_officer'].includes(role);

  const [tab, setTab] = useState('register');
  const [query, setQuery] = useState('');
  const [deptFilter, setDeptFilter] = useState('All');
  const [payslip, setPayslip] = useState(null);
  const [runOpen, setRunOpen] = useState(false);
  const [runForm, setRunForm] = useState({ period: 'November 2026', payDate: '2026-11-28', confirm: false });

  const { data, loading, error, reload } = useAsync(async () => {
    if (role === 'employee') return { selfPayslips: await payrollService.myPayslips() };
    const [runs, register, trend, deductions, totals] = await Promise.all([
      payrollService.runs(),
      payrollService.register('current'),
      payrollService.trend(),
      payrollService.deductions(),
      payrollService.totals(),
    ]);
    return { runs, register, trend, deductions, totals };
  }, [role]);

  const runAction = useAction((payload) => payrollService.process(payload));

  const register = data?.register?.rows || []; 
  const runs = data?.runs || [];
  const totals = data?.totals || {};
  const deductions = data?.deductions || [];
  const trend = data?.trend || [];

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return register.filter((r) => {
      const matchQ = !q || r.name.toLowerCase().includes(q) || r.employeeId.toLowerCase().includes(q);
      const matchD = deptFilter === 'All' || r.department === deptFilter;
      return matchQ && matchD;
    });
  }, [register, query, deptFilter]);

  const departments = useMemo(() => [...new Set(register.map((r) => r.department))], [register]);

  const deptChart = useMemo(() => {
    const map = {};
    register.forEach((r) => {
      map[r.department] = map[r.department] || { label: r.department, gross: 0, net: 0 };
      map[r.department].gross += r.gross;
      map[r.department].net += r.net;
    });
    return Object.values(map).sort((a, b) => b.gross - a.gross);
  }, [register]);

  const deductionChart = useMemo(() => {
    const sum = (k) => register.reduce((a, r) => a + (r[k] || 0), 0);
    return [
      { label: 'PAYE', value: sum('paye'), color: '#5B2BEF' },
      { label: 'NSSF', value: sum('nssf'), color: '#A78BFA' },
      { label: 'SHA', value: sum('sha'), color: '#241B63' },
      { label: 'Housing Levy', value: sum('ahl'), color: '#16A36A' },
      { label: 'Other', value: sum('other'), color: '#F59E0B' },
    ].filter((d) => d.value > 0);
  }, [register]);

  const exportRegister = () => {
    if (!filtered.length) return toast.warning('There are no rows to export.');
    exportToCsv('payroll-register', filtered, [
      ['Employee ID', 'employeeId'], ['Name', 'name'], ['Department', 'department'], ['Basic', 'basic'],
      ['Allowances', 'allowances'], ['Gross', 'gross'], ['PAYE', 'paye'], ['NSSF', 'nssf'], ['SHA', 'sha'],
      ['Housing Levy', 'ahl'], ['Other', 'other'], ['Total deductions', 'deductions'], ['Net pay', 'net'],
    ]);
    toast.success(`${filtered.length} payroll rows exported.`);
  };

  const openPayslip = async (row) => {
    const slip = await payrollService.payslip(row.employeeRef || row.employeeId, data?.totals?.period || 'current');
    setPayslip({ ...slip, employeeName: row.name, department: row.department });
  };

  const openSelfPayslip = async (row) => {
    try {
      const slip = await payrollService.payslip(null, row.period);
      setPayslip({ ...slip, employeeName: slip.name });
    } catch (err) {
      toast.error(err?.message || 'Could not load this payslip.');
    }
  };

  const printPayslip = () => {
    if (!payslip) return;
    const fmt = (v) => currency(v);
    printDocument(
      `Payslip ${payslip.employeeName}`,
      `<h1>Payslip — ${payslip.period}</h1>
       <p class="muted">${payslip.employeeName} · ${payslip.employeeId} · ${payslip.department}</p>
       <h2>Earnings</h2>
       <table><tr><th>Item</th><th>Amount (KES)</th></tr>
       <tr><td>Basic salary</td><td>${fmt(payslip.basic)}</td></tr>
       <tr><td>Allowances</td><td>${fmt(payslip.allowances)}</td></tr>
       <tr><td><strong>Gross</strong></td><td><strong>${fmt(payslip.gross)}</strong></td></tr></table>
       <h2>Deductions</h2>
       <table><tr><th>Item</th><th>Amount (KES)</th></tr>
       <tr><td>PAYE</td><td>${fmt(payslip.paye)}</td></tr>
       <tr><td>NSSF</td><td>${fmt(payslip.nssf)}</td></tr>
       <tr><td>SHA</td><td>${fmt(payslip.sha)}</td></tr>
       <tr><td>Affordable Housing Levy</td><td>${fmt(payslip.ahl)}</td></tr>
       <tr><td>Other</td><td>${fmt(payslip.other)}</td></tr>
       <tr><td><strong>Total deductions</strong></td><td><strong>${fmt(payslip.deductions)}</strong></td></tr></table>
       <h2>Net pay</h2>
       <p style="font-size:20px;font-weight:700;color:#241B63">${fmt(payslip.net)}</p>
       ${payslip.illustrative ? '<p class="muted" style="margin-top:28px">Illustrative statutory figures; verify current payroll configuration before payment.</p>' : ''}`
    );
    toast.info('Print view opened in a new tab.');
  };

  const submitRun = async () => {
    if (!runForm.confirm) return toast.warning('Tick the confirmation box before processing payroll.');
    await runAction.run({ period: runForm.period, payDate: runForm.payDate });
    toast.success(`${runForm.period} payroll is being processed. Statutory figures will be recalculated server-side.`, 'Run started');
    setRunOpen(false);
    setRunForm({ ...runForm, confirm: false });
  };

  if (loading) return <Loader label="Loading payroll…" />;
  if (error) return <ErrorState description={error} onRetry={reload} />;

  if (role === 'employee') {
    const slips = data?.selfPayslips || [];
    return (
      <div>
        <PageHeader title="My payslips" description="View your payroll history and download a copy of each payslip." />
        <section className="card divide-y divide-[#F0EDF8]">
          {slips.length ? slips.map((slip) => (
            <div key={slip.id} className="flex flex-wrap items-center gap-4 px-5 py-4">
              <div className="min-w-0 flex-1">
                <p className="text-[13px] font-semibold text-ink">{slip.period}</p>
                <p className="text-[11.5px] text-ink-muted">{slip.payDate ? 'Paid ' + dateShort(slip.payDate) : slip.status || 'Payslip available'}</p>
              </div>
              <div className="text-right">
                <p className="text-[10.5px] uppercase tracking-wide text-ink-muted">Net pay</p>
                <p className="font-semibold tabular-nums text-ink">{currency(slip.net)}</p>
              </div>
              <Button size="sm" variant="outline" icon={FileText} onClick={() => openSelfPayslip(slip)}>View payslip</Button>
            </div>
          )) : <div className="p-8 text-center text-[13px] text-ink-muted">No payslips are available yet.</div>}
        </section>
        <Modal open={!!payslip} onClose={() => setPayslip(null)} title="Payslip"
          subtitle={payslip?.period || ''} size="md"
          footer={<><Button variant="outline" onClick={() => setPayslip(null)}>Close</Button><Button icon={Printer} onClick={printPayslip}>Print / save PDF</Button></>}>
          {payslip && <div>
            <div className="flex items-center justify-between rounded-xl bg-brand-pale px-4 py-3">
              <div><p className="text-[11px] uppercase tracking-wide text-brand-deep/70">Net pay</p><p className="text-[22px] font-bold text-brand-deep">{currency(payslip.net)}</p></div>
              <div className="text-right"><p className="text-[11px] uppercase tracking-wide text-brand-deep/70">Gross</p><p className="text-[15px] font-semibold text-brand-deep">{currency(payslip.gross)}</p></div>
            </div>
            <div className="mt-4 grid gap-4 sm:grid-cols-2">
              <div><Line label="Basic salary" value={currency(payslip.basic)} /><Line label="Allowances" value={currency(payslip.allowances)} /><Line label="Gross" value={currency(payslip.gross)} strong /></div>
              <div><Line label="PAYE" value={currency(payslip.paye)} /><Line label="NSSF" value={currency(payslip.nssf)} /><Line label="SHA" value={currency(payslip.sha)} /><Line label="Housing Levy" value={currency(payslip.ahl)} /><Line label="Other" value={currency(payslip.other)} /><Line label="Total deductions" value={currency(payslip.deductions)} strong /></div>
            </div>
            {payslip.illustrative && <p className="mt-4 rounded-lg bg-warning/[0.07] px-3 py-2 text-[11px] text-[#8A5A05]">This payslip contains illustrative statutory figures.</p>}
          </div>}
        </Modal>
      </div>
    );
  }

  return (
    <div>
      <PageHeader
        title="Payroll"
        description="Monthly runs, a full register and payslips employees can trust."
        actions={
          <>
            <Button variant="outline" icon={Download} onClick={exportRegister}>Export register</Button>
            {canRun && <Button icon={PlayCircle} onClick={() => setRunOpen(true)}>Process payroll</Button>}
          </>
        }
      />

      {data?.register?.illustrative && (
      <div className="mb-5 flex items-start gap-2.5 rounded-xl border border-warning/30 bg-warning/[0.07] px-4 py-3">
        <AlertTriangle size={16} className="mt-0.5 shrink-0 text-[#B45309]" />
        <div>
          <p className="text-[12.5px] font-semibold text-[#8A5A05]">Illustrative figures — not a payroll calculator</p>
          <p className="mt-0.5 text-[11.5px] leading-relaxed text-[#8A5A05]/85">
            This payroll register is marked illustrative by the backend. Verify its statutory configuration before payment.
          </p>
        </div>
      </div>
      )}

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Gross payroll" value={currency(totals.gross || 0)} hint={`${totals.headcount || 0} employees`} icon={Wallet} tone="brand" />
        <StatCard label="Total deductions" value={currency(totals.deductions || 0)} hint="PAYE + statutory + other" icon={TrendingDown} tone="danger" />
        <StatCard label="Net payable" value={currency(totals.net || 0)} hint="After all deductions" icon={CheckCircle2} tone="success" />
        <StatCard label="Headcount" value={totals.headcount || 0} hint="On this run" icon={Users} tone="info" />
      </div>

      <div className="mt-5 grid gap-4 lg:grid-cols-3">
        <ChartCard title="Gross vs net by month" subtitle="Six month payroll trend" className="lg:col-span-2">
          <GroupedBar
            data={trend}
            xKey="label"
            keys={[
              { key: 'gross', label: 'Gross', color: '#5B2BEF' },
              { key: 'net', label: 'Net', color: '#A78BFA' },
            ]}
            height={250}
            formatter={(v) => currency(v)}
          />
        </ChartCard>
        <ChartCard title="Deduction mix" subtitle="Where the deductions go">
          <Donut data={deductionChart} height={200} innerRadius={52} outerRadius={76} formatter={(v) => currency(v)} />
        </ChartCard>
      </div>

      <section className="card mt-5 overflow-hidden">
        <div className="border-b border-[#F0EDF8] px-4 pt-4">
          <Tabs
            active={tab}
            onChange={setTab}
            tabs={[
              { value: 'register', label: 'Payroll register', count: register.length },
              { value: 'runs', label: 'Runs', count: runs.length },
              { value: 'departments', label: 'By department' },
              { value: 'deductions', label: 'Deduction setup' },
            ]}
          />
        </div>

        {tab === 'register' && (
          <>
            <div className="flex flex-col gap-3 p-4 lg:flex-row lg:items-center">
              <SearchBar value={query} onChange={setQuery} placeholder="Search employee or staff ID…" className="lg:max-w-sm lg:flex-1" />
              <div className="flex flex-wrap gap-2 lg:ml-auto">
                <FilterDropdown label="Department" options={departments} value={deptFilter} onChange={setDeptFilter} allLabel="All departments" />
              </div>
            </div>
            <DataTable
              pageSize={8}
              rows={filtered}
              rowKey={(r) => r.id}
              emptyTitle="No payroll rows"
              emptyDescription="No employee matches this filter."
              columns={[
                { key: 'name', header: 'Employee', sortable: true, render: (r) => (
                  <div>
                    <p className="text-[13px] font-semibold text-ink">{r.name}</p>
                    <p className="text-[11px] text-ink-muted">{r.employeeId} · {r.department}</p>
                  </div>
                ) },
                { key: 'basic', header: 'Basic', sortable: true, align: 'right', render: (r) => <span className="tabular-nums text-[12.5px]">{compactNumber(r.basic)}</span> },
                { key: 'gross', header: 'Gross', sortable: true, align: 'right', render: (r) => <span className="tabular-nums text-[12.5px] font-medium">{compactNumber(r.gross)}</span> },
                { key: 'deductions', header: 'Deductions', sortable: true, align: 'right', render: (r) => <span className="tabular-nums text-[12.5px] text-danger">-{compactNumber(r.deductions)}</span> },
                { key: 'net', header: 'Net pay', sortable: true, align: 'right', render: (r) => <span className="tabular-nums text-[12.5px] font-bold text-ink">{compactNumber(r.net)}</span> },
                {
                  key: 'actions',
                  header: '',
                  align: 'right',
                  render: (r) => (
                    <Button size="sm" variant="ghost" icon={FileText} onClick={() => openPayslip(r)}>Payslip</Button>
                  ),
                },
              ]}
            />
          </>
        )}

        {tab === 'runs' && (
          <div className="p-4">
            <div className="space-y-3">
              {runs.map((run) => (
                <div key={run.id} className="flex flex-col gap-3 rounded-xl border border-[#ECE9F6] p-4 sm:flex-row sm:items-center">
                  <div className="min-w-0 flex-1">
                    <div className="flex flex-wrap items-center gap-2">
                      <p className="text-[13.5px] font-semibold text-ink">{run.period}</p>
                      <StatusBadge status={run.status} />
                    </div>
                    <p className="mt-0.5 text-[11.5px] text-ink-muted">
                      {run.status === 'Paid' ? `Paid on ${dateShort(run.runDate)}` : 'Not yet paid'} · {run.employees} employees
                    </p>
                  </div>
                  <div className="grid grid-cols-3 gap-4 sm:gap-6">
                    <Stat label="Gross" value={currency(run.gross)} />
                    <Stat label="Deductions" value={currency(run.deductions)} />
                    <Stat label="Net" value={currency(run.net)} strong />
                  </div>
                  <Button
                    size="sm"
                    variant="outline"
                    icon={Download}
                    onClick={() => {
                      exportToCsv(`payroll-${run.id}`, register, [
                        ['Employee', 'name'], ['Gross', 'gross'], ['Deductions', 'deductions'], ['Net', 'net'],
                      ]);
                      toast.success(`${run.period} register exported.`);
                    }}
                  >
                    Register
                  </Button>
                </div>
              ))}
            </div>
          </div>
        )}

        {tab === 'departments' && (
          <div className="p-4">
            <Bars data={deptChart} dataKey="gross" xKey="label" height={320} horizontal formatter={(v) => currency(v)} />
          </div>
        )}

        {tab === 'deductions' && (
          <div className="p-4">
            <div className="divide-y divide-[#F0EDF8]">
              {deductions.map((d) => (
                <div key={d.code} className="flex flex-col gap-1 py-3.5 sm:flex-row sm:items-center sm:justify-between">
                  <div>
                    <p className="flex items-center gap-2 text-[13px] font-semibold text-ink">
                      {d.label}
                      <Badge tone="neutral">{d.code}</Badge>
                    </p>
                    <p className="text-[11.5px] text-ink-muted">{d.basis}</p>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="text-[11.5px] text-ink-muted">{d.note}</span>
                    <Badge tone={d.enabled ? 'success' : 'neutral'} dot>{d.enabled ? 'Enabled' : 'Off'}</Badge>
                  </div>
                </div>
              ))}
            </div>
            <p className="mt-4 rounded-lg bg-[#FBFAFE] px-3 py-2.5 text-[11.5px] leading-relaxed text-ink-muted ring-1 ring-inset ring-[#ECE9F6]">
              Deduction rates are owned by the payroll engine, never by the browser. This panel shows configuration only;
              changing rates requires backend authorisation and an audit entry.
            </p>
          </div>
        )}
      </section>

      {/* Payslip modal */}
      <Modal
        open={!!payslip}
        onClose={() => setPayslip(null)}
        title="Payslip"
        subtitle={payslip ? `${payslip.employeeName} · ${payslip.period}` : ''}
        size="md"
        footer={
          <>
            <Button variant="outline" onClick={() => setPayslip(null)}>Close</Button>
            <Button icon={Printer} onClick={printPayslip}>Print / save PDF</Button>
          </>
        }
      >
        {payslip && (
          <div>
            <div className="flex items-center justify-between rounded-xl bg-brand-pale px-4 py-3">
              <div>
                <p className="text-[11px] uppercase tracking-wide text-brand-deep/70">Net pay</p>
                <p className="text-[22px] font-bold text-brand-deep">{currency(payslip.net)}</p>
              </div>
              <div className="text-right">
                <p className="text-[11px] uppercase tracking-wide text-brand-deep/70">Gross</p>
                <p className="text-[15px] font-semibold text-brand-deep">{currency(payslip.gross)}</p>
              </div>
            </div>
            <div className="mt-4 grid gap-4 sm:grid-cols-2">
              <div>
                <p className="mb-2 text-[11px] font-semibold uppercase tracking-wide text-ink-muted">Earnings</p>
                <Line label="Basic salary" value={currency(payslip.basic)} />
                <Line label="Allowances" value={currency(payslip.allowances)} />
                <Line label="Gross" value={currency(payslip.gross)} strong />
              </div>
              <div>
                <p className="mb-2 text-[11px] font-semibold uppercase tracking-wide text-ink-muted">Deductions</p>
                <Line label="PAYE" value={currency(payslip.paye)} />
                <Line label="NSSF" value={currency(payslip.nssf)} />
                <Line label="SHA" value={currency(payslip.sha)} />
                <Line label="Housing Levy" value={currency(payslip.ahl)} />
                <Line label="Other" value={currency(payslip.other)} />
                <Line label="Total deductions" value={currency(payslip.deductions)} strong />
              </div>
            </div>
            <p className="mt-4 rounded-lg bg-warning/[0.07] px-3 py-2 text-[11px] leading-relaxed text-[#8A5A05]">
              Demo payslip. Statutory deductions are illustrative placeholders, not a legally accurate computation.
            </p>
          </div>
        )}
      </Modal>

      {/* Run payroll modal */}
      <Modal
        open={runOpen}
        onClose={() => setRunOpen(false)}
        title="Process payroll"
        subtitle="Runs once statutory schedules are confirmed for the period"
        footer={
          <>
            <Button variant="outline" onClick={() => setRunOpen(false)}>Cancel</Button>
            <Button icon={PlayCircle} loading={!!runAction.pending} onClick={submitRun}>Start run</Button>
          </>
        }
      >
        <div className="space-y-4">
          <Input label="Pay period" value={runForm.period} readOnly className="bg-[#FBFAFE]" />
          <Input label="Pay date" type="date" value={runForm.payDate} onChange={(e) => setRunForm({ ...runForm, payDate: e.target.value })} />
          <div className="rounded-xl border border-[#ECE9F6] bg-[#FBFAFE] p-4">
            <p className="text-[11px] font-semibold uppercase tracking-wide text-ink-muted">What this run will include</p>
            <ul className="mt-2 space-y-1.5 text-[12.5px] text-ink-muted">
              <li>• {register.length} employees on the payroll register</li>
              <li>• Attendance and unpaid-leave adjustments for the period</li>
              <li>• Statutory deductions recalculated by the payroll engine</li>
              <li>• Payslip generation for every employee</li>
            </ul>
          </div>
          <label className="flex items-start gap-2.5 rounded-xl border border-warning/30 bg-warning/[0.06] p-3.5 text-[12.5px] leading-relaxed text-[#8A5A05] cursor-pointer">
            <input
              type="checkbox"
              checked={runForm.confirm}
              onChange={(e) => setRunForm({ ...runForm, confirm: e.target.checked })}
              className="mt-0.5 h-4 w-4 shrink-0 accent-brand"
            />
            I understand this creates a payroll run that must be reviewed and approved before any bank payment is released.
          </label>
        </div>
      </Modal>
    </div>
  );
}

function Stat({ label, value, strong }) {
  return (
    <div className="min-w-0">
      <p className="text-[10.5px] uppercase tracking-wide text-ink-muted">{label}</p>
      <p className={cn('truncate text-[12.5px] tabular-nums', strong ? 'font-bold text-ink' : 'font-medium text-ink')}>
        {value}
      </p>
    </div>
  );
}

function Line({ label, value, strong }) {
  return (
    <div className={cn('flex items-center justify-between gap-3 py-1.5 text-[12.5px]', strong && 'border-t border-[#F0EDF8] pt-2 font-semibold')}>
      <span className={strong ? 'text-ink' : 'text-ink-muted'}>{label}</span>
      <span className="tabular-nums text-ink">{value}</span>
    </div>
  );
}
