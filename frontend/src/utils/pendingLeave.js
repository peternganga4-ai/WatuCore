/**
 * Rules for the sidebar's pending-leave badge. Display only: the backend
 * decides who may see and decide leave (GET /leave-requests/pending already
 * excludes the approver's own requests).
 */
export const LEAVE_DECIDE_PERMISSIONS = ['leave:approve', 'leave:manage'];

/** Only leave approvers have a pending queue (others would get a 403). */
export function canSeePendingLeave(permissions) {
  return (permissions || []).some((permission) => LEAVE_DECIDE_PERMISSIONS.includes(permission));
}

const onLeavePage = (path) => (path || '').startsWith('/app/leave');

/**
 * Refresh when navigation enters or leaves the leave page (where decisions are
 * made), not on every route change, to avoid needless requests.
 */
export function crossesLeavePage(previousPath, nextPath) {
  return onLeavePage(previousPath) !== onLeavePage(nextPath);
}

export function pendingCount(requests) {
  return Array.isArray(requests) ? requests.length : 0;
}
