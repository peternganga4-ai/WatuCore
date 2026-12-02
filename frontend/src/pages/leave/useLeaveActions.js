import { useState } from 'react';
import { useAction } from '../../hooks/useAsync';
import { leaveService } from '../../services/leave';
import { daysBetween, today } from './leaveDates';

export { useLeaveCancel } from './useLeaveCancel';

const EMPTY_FORM = { type: '', start: '', end: '', reason: '', handover: '' };

/** The "Apply for leave" dialog. Balance and notice rules are enforced by the API. */
export function useApplyLeave({ types, reload, toast }) {
  const [applyOpen, setApplyOpen] = useState(false);
  const [form, setForm] = useState(EMPTY_FORM);
  const applyAction = useAction((payload) => leaveService.apply(payload));

  const submitApply = async () => {
    if (!form.type) return toast.warning('Choose a leave type.');
    if (!form.start || !form.end) return toast.warning('Pick both a start and an end date.');
    if (new Date(form.end) < new Date(form.start)) {
      return toast.warning('The end date cannot be before the start date.');
    }
    const days = daysBetween(form.start, form.end);
    const typeMeta = types.find((t) => t.name === form.type);

    let created;
    try {
      created = await applyAction.run({ ...form, days });
    } catch (err) {
      return toast.error(err?.message || 'Your leave request could not be submitted.');
    }
    // Reload from the API: the server counts the chargeable days and holds the balance.
    await reload();
    const counted = created?.days ?? days;
    const plural = counted === 1 ? '' : 's';
    toast.success(
      `${counted} day${plural} of ${form.type.toLowerCase()} leave submitted for approval.`,
      'Request sent',
    );
    setApplyOpen(false);
    setForm(EMPTY_FORM);
    if (typeMeta?.noticeDays && daysBetween(today(), form.start) < typeMeta.noticeDays) {
      toast.info(
        `${typeMeta.name} leave normally needs ${typeMeta.noticeDays} days notice`
          + ' — your manager may follow up.',
      );
    }
  };

  return { applyOpen, setApplyOpen, form, setForm, pending: !!applyAction.pending, submitApply };
}

/** Approve/reject dialog. The API refuses self-approval and out-of-scope requests. */
export function useLeaveDecision({ setData, toast }) {
  const [decision, setDecision] = useState(null); // { request, action }
  const [comment, setComment] = useState('');
  const decideAction = useAction(
    (payload) => leaveService.decide(payload.id, payload.status, payload.comment),
  );

  const submitDecision = async () => {
    if (!decision) return;
    const status = decision.action === 'approve' ? 'Approved' : 'Rejected';
    try {
      await decideAction.run({ id: decision.request.id, status, comment });
    } catch (err) {
      return toast.error(err?.message || 'The decision could not be saved.');
    }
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

  return { decision, setDecision, comment, setComment, pending: !!decideAction.pending, submitDecision };
}
