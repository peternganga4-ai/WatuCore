import { useMemo, useState } from 'react';
import { UserPlus, Users, ShieldCheck, UserX } from 'lucide-react';
import PageHeader from '../../components/layout/PageHeader';
import Card from '../../components/common/Card';
import Button from '../../components/common/Button';
import Badge from '../../components/common/Badge';
import Modal from '../../components/common/Modal';
import { Input, Select } from '../../components/common/Input';
import { Loader } from '../../components/common/Spinner';
import ErrorState from '../../components/common/ErrorState';
import useAsync from '../../hooks/useAsync';
import { adminService } from '../../services/admin';
import { useAuth } from '../../context/AuthContext';
import { useUI } from '../../context/UIContext';

const EMPTY_FORM = { name: '', email: '', title: '', role: '' };

export default function UsersPage() {
  const { user } = useAuth();
  const { toast } = useUI();
  const [inviteOpen, setInviteOpen] = useState(false);
  const [form, setForm] = useState(EMPTY_FORM);
  const [saving, setSaving] = useState(false);
  const { data, loading, error, reload } = useAsync(async () => {
    const [users, roles] = await Promise.all([adminService.users(), adminService.roles()]);
    return { users, roles };
  }, []);

  const assignableRoles = useMemo(() => (data?.roles || []).filter((role) =>
    role.permissions.every((permission) => user?.permissions?.includes(permission))
  ), [data, user?.permissions]);

  if (loading) return <Loader label="Loading user accounts…" />;
  if (error) return <ErrorState description={error} onRetry={reload} />;

  const invite = async (event) => {
    event.preventDefault();
    setSaving(true);
    try {
      await adminService.inviteUser(form);
      toast.success('Invitation sent to ' + form.email + '.');
      setInviteOpen(false);
      setForm(EMPTY_FORM);
      await reload();
    } catch (err) {
      toast.error(err?.message || 'Could not invite this user.');
    } finally {
      setSaving(false);
    }
  };

  const changeRole = async (account, role) => {
    try {
      await adminService.updateUser(account.id, { role });
      toast.success('Account role updated for ' + account.name + '.');
      await reload();
    } catch (err) {
      toast.error(err?.message || 'Could not update this role.');
    }
  };

  const deactivate = async (account) => {
    if (!window.confirm('Deactivate the account for ' + account.name + '?')) return;
    try {
      await adminService.deactivateUser(account.id);
      toast.success('Account deactivated for ' + account.name + '.');
      await reload();
    } catch (err) {
      toast.error(err?.message || 'Could not deactivate this account.');
    }
  };

  return (
    <div>
      <PageHeader title="User management" description="Invite colleagues and manage access to this organisation." actions={<Button icon={UserPlus} onClick={() => setInviteOpen(true)}>Invite user</Button>} />
      <Card header={{ title: 'Workspace accounts', subtitle: data.users.length + ' accounts', action: <Users size={17} className="text-brand" /> }}>
        <div className="overflow-x-auto">
          <table className="w-full min-w-[680px] text-left text-[12.5px]">
            <thead><tr className="border-b border-[#ECE9F6] text-[11px] uppercase tracking-wide text-ink-muted"><th className="pb-3">User</th><th className="pb-3">Role</th><th className="pb-3">Status</th><th className="pb-3 text-right">Actions</th></tr></thead>
            <tbody>{data.users.map((account) => (
              <tr key={account.id} className="border-b border-[#F0EDF8] last:border-0">
                <td className="py-3"><p className="font-semibold text-ink">{account.name}</p><p className="text-[11px] text-ink-muted">{account.email}</p></td>
                <td className="py-3">
                  <Select aria-label={'Role for ' + account.name} value={account.role} disabled={account.status !== 'Active' || account.id === user.id} options={assignableRoles.map((role) => ({ value: role.key, label: role.name }))} onChange={(event) => changeRole(account, event.target.value)} />
                </td>
                <td className="py-3"><Badge tone={account.status === 'Active' ? 'success' : 'warning'}>{account.status}</Badge></td>
                <td className="py-3 text-right"><Button size="sm" variant="ghost" icon={UserX} disabled={account.status !== 'Active' || account.id === user.id} onClick={() => deactivate(account)}>Deactivate</Button></td>
              </tr>
            ))}</tbody>
          </table>
        </div>
      </Card>
      <p className="mt-3 flex items-center gap-1.5 text-[11.5px] text-ink-muted"><ShieldCheck size={13} /> The backend limits role assignments to permissions your account already holds.</p>

      <Modal open={inviteOpen} onClose={() => setInviteOpen(false)} title="Invite a user" subtitle="They will receive a secure link to activate their account."
        footer={<><Button variant="outline" onClick={() => setInviteOpen(false)}>Cancel</Button><Button icon={UserPlus} loading={saving} onClick={() => document.getElementById('user-invite-form')?.requestSubmit()}>Send invitation</Button></>}>
        <form id="user-invite-form" onSubmit={invite} className="space-y-4">
          <Input label="Full name" required value={form.name} onChange={(event) => setForm({ ...form, name: event.target.value })} />
          <Input label="Email" type="email" required value={form.email} onChange={(event) => setForm({ ...form, email: event.target.value })} />
          <Input label="Job title" value={form.title} onChange={(event) => setForm({ ...form, title: event.target.value })} />
          <Select label="Role" required placeholder="Choose a role" value={form.role} options={assignableRoles.map((role) => ({ value: role.key, label: role.name }))} onChange={(event) => setForm({ ...form, role: event.target.value })} />
        </form>
      </Modal>
    </div>
  );
}
