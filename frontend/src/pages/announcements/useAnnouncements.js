import { useState } from 'react';
import useAsync, { useAction } from '../../hooks/useAsync';
import { notificationService } from '../../services/notifications';
import { announcementService } from '../../services/announcements';
import { employeeService } from '../../services/employees';

/**
 * Announcements plus, for managers, the tenant's departments and employees used
 * to pick and label audiences. The API scopes both lists to the caller's tenant.
 */
export function useAnnouncements(canManage, toast) {
  const list = useAsync(() => notificationService.announcements(), []);
  const lookups = useAsync(async () => {
    if (!canManage) return { departments: [], employees: [] };
    const [departments, employees] = await Promise.all([
      employeeService.departments(), employeeService.list({ perPage: 200 }),
    ]);
    // Deactivated people cannot be chosen as an audience.
    return { departments, employees: employees.filter((e) => e.status !== 'Deactivated') };
  }, [canManage]);

  const [editing, setEditing] = useState(null); // null, 'new' or an announcement
  const [confirming, setConfirming] = useState(null); // { id } or { payload } awaiting confirmation
  const action = useAction(async (fn) => fn());

  const done = async (message) => {
    toast.success(message);
    setEditing(null);
    setConfirming(null);
    await list.reload();
  };
  const fail = (err) => toast.error(err?.message || 'The announcement could not be saved.');

  const saveDraft = (payload) => action.run(() => announcementService.create({ ...payload, publish: false }))
    .then(() => done('Draft saved. Nobody has been notified yet.')).catch(fail);
  const saveChanges = (id, payload) => action.run(() => announcementService.update(id, payload))
    .then(() => done('Announcement updated. No new notifications were sent.')).catch(fail);
  // Publishing notifies the audience, so it always follows a confirmation step;
  // drafts and edits never notify anyone.
  const confirmPublish = () => {
    const { id, payload } = confirming;
    const run = id
      ? () => announcementService.publish(id)
      : () => announcementService.create({ ...payload, publish: true });
    return action.run(run).then(() => done('Announcement published and its audience notified.')).catch(fail);
  };
  const remove = (id) => action.run(() => announcementService.remove(id))
    .then(() => done('Announcement deleted.')).catch(fail);

  return {
    list, lookups: lookups.data || { departments: [], employees: [] }, pending: !!action.pending,
    editing, setEditing, confirming, setConfirming, saveDraft, saveChanges, confirmPublish, remove,
  };
}
