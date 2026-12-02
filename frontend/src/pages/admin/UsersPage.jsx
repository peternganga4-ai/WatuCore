import { useMemo, useState } from 'react';
import { UserPlus, Users, ShieldCheck } from 'lucide-react';
import PageHeader from '../../components/layout/PageHeader';
import Card from '../../components/common/Card';
import Button from '../../components/common/Button';
import Badge from '../../components/common/Badge';
import { Select } from '../../components/common/Input';
import { Loader } from '../../components/common/Spinner';
import ErrorState from '../../components/common/ErrorState';
import InviteUserModal from '../../components/admin/InviteUserModal';
import LinkEmployeeModal from '../../components/admin/LinkEmployeeModal';
import UserRowActions from '../../components/admin/UserRowActions';
import useAsync from '../../hooks/useAsync';
import { adminService } from '../../services/admin';
import { useAuth } from '../../context/AuthContext';
import { useUI } from '../../context/UIContext';

export default function UsersPage() {
  const { user } = useAuth();
  const { toast } = useUI();
  const [inviteOpen, setInviteOpen] = useState(false);
  const [linking, setLinking] = useState(null);
  const { data, loading, error, reload } = useAsync(async () => {
    const [users, roles, employees] = await Promise.all([
      adminService.users(), adminService.roles(), adminService.linkableEmployees(),
    ]);
    return { users, roles, employees };
  }, []);

  // The backend decides who may assign which role (core/role_delegation.py); the
  // frontend only shows what /admin/roles marks as assignable for this user.
  const assignableRoles = useMemo(() => (data?.roles || []).filter((role) => role.assignable), [data]);

  if (loading) return <Loader label="Loading user accounts…" />;
  if (error) return <ErrorState description={error} onRetry={reload} />;

  const changeRole = async (account, role) => {
    try {
      await adminService.updateUser(account.id, { role });
      toast.success('Account role updated for ' + account.name + '.');
      await reload();
    } catch (err) {
      toast.error(err?.message || 'Could not update this role.');
    }
  };

  const roleOptions = assignableRoles.map((role) => ({ value: role.key, label: role.name }));
  return (
    <div>
      <PageHeader title="User management"
        description="Invite colleagues and manage access to this organisation."
        actions={<Button icon={UserPlus} onClick={() => setInviteOpen(true)}>Invite user</Button>} />
      <Card header={{ title: 'Workspace accounts', subtitle: data.users.length + ' accounts',
        action: <Users size={17} className="text-brand" /> }}>
        <div className="overflow-x-auto">
          <table className="w-full min-w-[680px] text-left text-[12.5px]">
            <thead>
              <tr className="border-b border-[#ECE9F6] text-[11px] uppercase tracking-wide text-ink-muted">
                <th className="pb-3">User</th><th className="pb-3">Role</th><th className="pb-3">Status</th>
                <th className="pb-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody>{data.users.map((account) => (
              <tr key={account.id} className="border-b border-[#F0EDF8] last:border-0">
                <td className="py-3">
                  <p className="font-semibold text-ink">{account.name}</p>
                  <p className="text-[11px] text-ink-muted">{account.email}</p>
                </td>
                <td className="py-3">
                  <Select aria-label={'Role for ' + account.name} value={account.role}
                    options={roleOptions}
                    disabled={account.status !== 'Active' || account.id === user.id}
                    onChange={(event) => changeRole(account, event.target.value)} />
                </td>
                <td className="py-3">
                  <Badge tone={account.status === 'Active' ? 'success' : 'warning'}>{account.status}</Badge>
                </td>
                <td className="py-3 text-right">
                  <UserRowActions account={account} isSelf={account.id === user.id}
                    onLink={setLinking} onChanged={reload} />
                </td>
              </tr>
            ))}</tbody>
          </table>
        </div>
      </Card>
      <p className="mt-3 flex items-center gap-1.5 text-[11.5px] text-ink-muted">
        <ShieldCheck size={13} />
        The server decides which roles you can assign and which employee records can be linked.
      </p>
      <InviteUserModal open={inviteOpen} onClose={() => setInviteOpen(false)} roles={assignableRoles}
        employees={data.employees} onInvited={reload} />
      <LinkEmployeeModal account={linking} employees={data.employees}
        onClose={() => setLinking(null)} onLinked={reload} />
    </div>
  );
}
