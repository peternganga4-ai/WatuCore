import { useMemo } from 'react';
import { useUI } from '../../context/UIContext';
import { Building2, Users, Wallet, Activity } from 'lucide-react';
import PageHeader from '../../components/layout/PageHeader';
import StatCard from '../../components/common/StatCard';
import ChartCard from '../../components/charts/ChartCard';
import { TrendArea } from '../../components/charts';
import Card from '../../components/common/Card';
import Badge from '../../components/common/Badge';
import { Loader } from '../../components/common/Spinner';
import ErrorState from '../../components/common/ErrorState';
import useAsync from '../../hooks/useAsync';
import { adminService } from '../../services/admin';
import { currency, dateShort } from '../../utils/format';

export default function PlatformPage() {
  const { toast } = useUI();
  const { data, loading, error, reload } = useAsync(async () => {
    const [stats, tenants, revenue, logs] = await Promise.all([adminService.platformStats(), adminService.tenants(), adminService.revenue(), adminService.auditLogs()]);
    return { stats, tenants, revenue, logs };
  }, []);
  const recentLogs = useMemo(() => data?.logs.slice(0, 5) || [], [data]);
  if (loading) return <Loader label="Loading platform overview…" />;
  if (error) return <ErrorState description={error} onRetry={reload} />;
  const { stats, tenants, revenue } = data;
  return (
    <div>
      <PageHeader title="Platform overview" description="Service health and tenant activity across the HRMS platform." />
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4"><StatCard label="Tenants" value={stats.tenants} icon={Building2} tone="brand" hint={`${stats.activeTenants} active`} /><StatCard label="Employees" value={stats.totalEmployees} icon={Users} tone="success" hint="Across all tenants" /><StatCard label="Monthly revenue" value={currency(stats.mrr)} icon={Wallet} tone="dark" hint="Current MRR" /><StatCard label="Trial tenants" value={stats.trialing} icon={Activity} tone="info" hint="Current subscription state" /></div>
      <div className="mt-5 grid gap-5 lg:grid-cols-2"><ChartCard title="Revenue trend" subtitle="Monthly recurring revenue"><TrendArea data={revenue} formatter={(value) => currency(value)} height={240} /></ChartCard><Card header={{ title: 'Tenant accounts', subtitle: 'Subscription and account health' }}><ul className="divide-y divide-[#F0EDF8]">{tenants.map((tenant) => <li key={tenant.id} className="flex items-center gap-3 py-3 first:pt-0 last:pb-0"><span className="grid h-9 w-9 place-items-center rounded-lg bg-brand-pale text-brand"><Building2 size={15} /></span><div className="min-w-0 flex-1"><p className="truncate text-[12.5px] font-semibold text-ink">{tenant.name}</p><p className="text-[11px] text-ink-muted">{tenant.employees} employees · {tenant.plan}</p></div><Badge tone={tenant.status === 'Active' ? 'success' : tenant.status === 'Trial' ? 'warning' : 'neutral'}>{tenant.status}</Badge><button type="button" className="ml-2 rounded-lg border border-[#ECE9F6] px-2.5 py-1.5 text-[11px] font-semibold text-brand-deep hover:bg-brand-pale" onClick={async () => { try { const status = tenant.status === 'Suspended' ? 'Active' : 'Suspended'; await adminService.setTenantStatus(tenant.id, status); toast.success(tenant.name + ' set to ' + status + '.'); reload(); } catch (err) { toast.error(err?.message || 'Could not update tenant status.'); } }}>{tenant.status === 'Suspended' ? 'Reactivate' : 'Suspend'}</button></li>)}</ul></Card></div>
      <Card className="mt-5" header={{ title: 'Recent audit activity', subtitle: 'Latest platform and tenant events' }}><ul className="divide-y divide-[#F0EDF8]">{recentLogs.map((log) => <li key={log.id} className="flex flex-wrap items-center gap-2 py-3 first:pt-0 last:pb-0"><p className="min-w-0 flex-1 text-[12.5px] font-medium text-ink">{log.action}<span className="ml-1 font-normal text-ink-muted">· {log.actor} · {log.target}</span></p><span className="text-[11px] text-ink-muted">{dateShort(log.time)}</span><Badge tone={log.severity === 'danger' ? 'danger' : log.severity === 'warning' ? 'warning' : 'neutral'}>{log.severity}</Badge></li>)}</ul></Card>
    </div>
  );
}
