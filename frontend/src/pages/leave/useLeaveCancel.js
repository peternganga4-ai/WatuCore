import { useState } from 'react';
import { useAction } from '../../hooks/useAsync';
import { leaveService } from '../../services/leave';

/**
 * Cancelling one's own leave request after a confirmation dialog.
 * The API decides who may cancel (requester before the leave starts, or an
 * approver), restores the balance, notifies approvers and writes the audit entry.
 */
export function useLeaveCancel({ reload, toast }) {
  const [cancelling, setCancelling] = useState(null); // the request awaiting confirmation
  const cancelAction = useAction((id) => leaveService.cancel(id));

  const confirmCancel = async () => {
    if (!cancelling) return;
    try {
      await cancelAction.run(cancelling.id);
    } catch (err) {
      return toast.error(err?.message || 'The request could not be cancelled.');
    }
    toast.success(`Your ${cancelling.type.toLowerCase()} leave request was cancelled.`,
      'Request cancelled');
    setCancelling(null);
    await reload();
  };

  return { cancelling, setCancelling, pending: !!cancelAction.pending, confirmCancel };
}
