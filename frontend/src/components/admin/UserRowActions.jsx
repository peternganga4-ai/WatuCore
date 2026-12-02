import { Link2, Send, Unlink, UserX } from 'lucide-react';
import Button from '../common/Button';
import { adminService } from '../../services/admin';
import { useUI } from '../../context/UIContext';
import { announceDelivery } from '../../utils/invitationDelivery';

const PENDING = 'Pending Verification';

/**
 * Per-account actions on the user-management table. The backend decides what is
 * allowed (e.g. a department manager cannot be unlinked); errors are shown as toasts.
 */
export default function UserRowActions({ account, isSelf, onLink, onChanged }) {
  const { toast } = useUI();

  const run = async (action, success, failure) => {
    try {
      const result = await action();
      // `success` is a message, or a function that reports the result itself.
      if (typeof success === 'function') success(result);
      else toast.success(success);
      await onChanged();
    } catch (err) {
      toast.error(err?.message || failure);
    }
  };

  const resend = () => run(() => adminService.resendInvitation(account.id),
    (result) => announceDelivery(toast, result, account.email), 'Could not resend the invitation.');

  const unlink = () => {
    if (!window.confirm('Unlink ' + account.name + ' from their employee record?')) return;
    run(() => adminService.updateUser(account.id, { employeeRef: null }),
      account.name + ' is no longer linked to an employee record.', 'Could not unlink this account.');
  };

  const deactivate = () => {
    if (!window.confirm('Deactivate the account for ' + account.name + '?')) return;
    run(() => adminService.deactivateUser(account.id),
      'Account deactivated for ' + account.name + '.', 'Could not deactivate this account.');
  };

  return (
    <div className="flex flex-wrap justify-end gap-1">
      {account.status === PENDING && (
        <Button size="sm" variant="ghost" icon={Send} onClick={resend}>Resend invite</Button>
      )}
      {account.employeeRef ? (
        <Button size="sm" variant="ghost" icon={Unlink} disabled={isSelf} onClick={unlink}>Unlink</Button>
      ) : (
        account.status !== 'Inactive' && (
          <Button size="sm" variant="ghost" icon={Link2} onClick={() => onLink(account)}>
            Link employee
          </Button>
        )
      )}
      <Button size="sm" variant="ghost" icon={UserX} disabled={account.status !== 'Active' || isSelf}
        onClick={deactivate}>Deactivate</Button>
    </div>
  );
}
