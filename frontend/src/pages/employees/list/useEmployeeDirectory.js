import { useMemo, useState } from 'react';
import useAsync from '../../../hooks/useAsync';
import { employeeService } from '../../../services/employees';

/**
 * The employee directory with client-side search and filters over the rows the
 * API returned (the API already scoped them to the caller's organisation and role).
 */
export function useEmployeeDirectory() {
  const [query, setQuery] = useState('');
  const [department, setDepartment] = useState('All');
  const [status, setStatus] = useState('All');
  const [type, setType] = useState('All');

  const { data: employees, setData, loading, error, reload } = useAsync(
    // One page of up to 200, the API's maximum; larger tenants would need paging here.
    () => employeeService.list({ perPage: 200 }),
    [],
  );

  const stats = useMemo(() => {
    const list = employees || [];
    const active = list.filter((e) => e.status === 'Active').length;
    return {
      total: list.length,
      active,
      probation: list.filter((e) => e.status === 'Probation').length,
      inactive: list.filter((e) => ['Deactivated', 'Suspended'].includes(e.status)).length,
      onLeave: list.filter((e) => e.status === 'On Leave').length,
    };
  }, [employees]);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return (employees || []).filter((e) => {
      const matchesQuery =
        !q ||
        e.name.toLowerCase().includes(q) ||
        e.email.toLowerCase().includes(q) ||
        e.employeeId.toLowerCase().includes(q) ||
        e.position.toLowerCase().includes(q);
      const matchesDept = department === 'All' || e.department === department;
      const matchesStatus = status === 'All' || e.status === status;
      const matchesType = type === 'All' || e.employmentType === type;
      return matchesQuery && matchesDept && matchesStatus && matchesType;
    });
  }, [employees, query, department, status, type]);

  const clearFilters = () => {
    setQuery('');
    setDepartment('All');
    setStatus('All');
    setType('All');
  };

  const filters = {
    query, setQuery, department, setDepartment, status, setStatus, type, setType, clearFilters,
  };
  return { setData, loading, error, reload, stats, filtered, filters };
}
