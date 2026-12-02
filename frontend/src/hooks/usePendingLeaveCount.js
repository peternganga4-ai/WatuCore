import { useCallback, useEffect, useRef, useState } from 'react';
import { useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { leaveService } from '../services/leave';
import { canSeePendingLeave, crossesLeavePage, pendingCount } from '../utils/pendingLeave';

/**
 * Number of leave requests waiting for the signed-in approver (sidebar badge).
 * Called once in AppLayout and passed to both sidebars, so it never fetches twice.
 * Non-approvers get 0 without a request; loading and errors also show 0 (no
 * badge), because the leave page itself reports problems.
 */
export default function usePendingLeaveCount() {
  const { user } = useAuth();
  const { pathname } = useLocation();
  const [count, setCount] = useState(0);
  const lastPath = useRef(pathname);
  const allowed = canSeePendingLeave(user?.permissions);

  const load = useCallback(() => {
    let active = true;
    leaveService.pending()
      .then((requests) => { if (active) setCount(pendingCount(requests)); })
      .catch(() => { if (active) setCount(0); });
    return () => { active = false; };
  }, []);

  useEffect(() => {
    if (!allowed) {
      setCount(0);
      return undefined;
    }
    return load();
  }, [allowed, load]);

  useEffect(() => {
    const previous = lastPath.current;
    lastPath.current = pathname;
    // Re-count when entering or leaving the leave page, where approvals change the number.
    if (allowed && crossesLeavePage(previous, pathname)) return load();
    return undefined;
  }, [allowed, load, pathname]);

  return count;
}
