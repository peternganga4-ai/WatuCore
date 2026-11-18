import { useState } from 'react';
import { Bell, Building2, ShieldCheck, Save } from 'lucide-react';
import PageHeader from '../../components/layout/PageHeader';
import Card from '../../components/common/Card';
import Button from '../../components/common/Button';
import Badge from '../../components/common/Badge';
import useAsync from '../../hooks/useAsync';
import { Loader } from '../../components/common/Spinner';
import ErrorState from '../../components/common/ErrorState';
import { notificationService } from '../../services/notifications';
import { useAuth } from '../../context/AuthContext';
import { useTenant } from '../../context/TenantContext';
import { useUI } from '../../context/UIContext';

export default function SettingsPage() {
  const { user, role } = useAuth();
  const { org } = useTenant();
  const { toast } = useUI();
  const { data, loading, error, reload } = useAsync(() => notificationService.preferences(), []);
  const [preferences, setPreferences] = useState(null);
  if (loading) return <Loader label="Loading settings…" />;
  if (error) return <ErrorState description={error} onRetry={reload} />;
  const current = preferences || data;
  const toggle = (channel, key) => setPreferences((prev) => {
    const source = prev || data;
    return { ...source, [channel]: { ...source[channel], [key]: !source[channel][key] } };
  });
  const save = async () => { try { await notificationService.savePreferences(current); toast.success('Your notification preferences have been saved.'); } catch (err) { toast.error(err.message || 'Could not save notification preferences.'); } };
  return (
    <div>
      <PageHeader title="Settings" description="Manage your account details and notification preferences." actions={<Button icon={Save} onClick={save}>Save changes</Button>} />
      <div className="grid gap-5 lg:grid-cols-2">
        <Card header={{ title: 'Account', subtitle: 'Your workspace identity', action: <Badge tone="brand">{role?.replace(/_/g, ' ')}</Badge> }}>
          <dl className="space-y-3 text-[12.5px]"><div className="flex justify-between gap-4"><dt className="text-ink-muted">Name</dt><dd className="font-semibold text-ink">{user?.name || '—'}</dd></div><div className="flex justify-between gap-4"><dt className="text-ink-muted">Email</dt><dd className="font-semibold text-ink">{user?.email || '—'}</dd></div><div className="flex justify-between gap-4"><dt className="text-ink-muted">Employee ID</dt><dd className="font-semibold text-ink">{user?.employeeId || '—'}</dd></div></dl>
        </Card>
        <Card header={{ title: 'Organisation', subtitle: 'Current workspace' }}><div className="flex items-center gap-3"><span className="grid h-10 w-10 place-items-center rounded-xl bg-brand-pale text-brand"><Building2 size={18} /></span><div><p className="text-[13px] font-semibold text-ink">{org?.name || 'Platform workspace'}</p><p className="text-[11.5px] text-ink-muted">Organisation settings are managed by your administrator.</p></div></div></Card>
      </div>
      <Card className="mt-5" header={{ title: 'Notification preferences', subtitle: 'Choose which updates you receive by channel', action: <Bell size={17} className="text-brand" /> }}>
        <div className="overflow-x-auto"><table className="w-full min-w-[520px] text-left text-[12.5px]"><thead><tr className="border-b border-[#ECE9F6] text-[11px] uppercase tracking-wide text-ink-muted"><th className="pb-3">Notification type</th>{['email', 'sms', 'inApp'].map((channel) => <th key={channel} className="pb-3 text-center">{channel === 'inApp' ? 'In app' : channel.toUpperCase()}</th>)}</tr></thead><tbody>{Object.keys(current.email).map((key) => <tr key={key} className="border-b border-[#F0EDF8] last:border-0"><td className="py-3 font-medium capitalize text-ink">{key}</td>{['email', 'sms', 'inApp'].map((channel) => <td key={channel} className="py-3 text-center"><input type="checkbox" checked={!!current[channel][key]} onChange={() => toggle(channel, key)} aria-label={`${key} ${channel} notifications`} className="h-4 w-4 accent-[#5B2BEF]" /></td>)}</tr>)}</tbody></table></div>
      </Card>
      <p className="mt-4 flex items-center gap-1.5 text-[11.5px] text-ink-muted"><ShieldCheck size={13} /> Your account security is managed by your organisation administrator.</p>
    </div>
  );
}
