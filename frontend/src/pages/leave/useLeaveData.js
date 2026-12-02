import { useMemo, useState } from 'react';
import useAsync from '../../hooks/useAsync';
import { leaveService } from '../../services/leave';

/** The request scope a role asks for; the API still scopes every result to the caller. */
const scopeFor = (role) => (role === 'employee' ? 'mine' : role === 'dept_manager' ? 'team' : 'all');

/** Loads leave requests, types, balances and monthly usage. */
export function useLeaveData(role) {
  return useAsync(async () => {
    const [requests, types, balances, usage] = await Promise.all([
      leaveService.list({ scope: scopeFor(role) }),
      leaveService.types(),
      leaveService.balances(),
      leaveService.usage(),
    ]);
    return { requests, types, balances, usage };
  }, []);
}

/** Tab, search and type filters over the loaded requests, plus status counts. */
export function useLeaveFilters(requests, user) {
  const [tab, setTab] = useState('all');
  const [query, setQuery] = useState('');
  const [typeFilter, setTypeFilter] = useState('All');

  const stats = useMemo(() => ({
    pending: requests.filter((r) => r.status === 'Pending').length,
    approved: requests.filter((r) => r.status === 'Approved').length,
    rejected: requests.filter((r) => r.status === 'Rejected').length,
    days: requests.filter((r) => r.status === 'Approved').reduce((a, r) => a + (r.days || 0), 0),
  }), [requests]);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return requests.filter((r) => {
      // 'all' and 'mine' filter by owner; the other tabs are request statuses.
      const matchTab = tab === 'all' || tab === 'mine'
        ? tab === 'all' || r.employeeRef === user?.employeeRef
        : r.status.toLowerCase() === tab;
      const matchQ = !q || r.name.toLowerCase().includes(q) || r.department.toLowerCase().includes(q)
        || r.reason.toLowerCase().includes(q);
      const matchT = typeFilter === 'All' || r.type === typeFilter;
      return matchTab && matchQ && matchT;
    });
  }, [requests, tab, query, typeFilter, user]);

  return { tab, setTab, query, setQuery, typeFilter, setTypeFilter, stats, filtered };
}
