import { useMemo, useState } from 'react';
import useAsync from '../../hooks/useAsync';
import { attendanceService } from '../../services/attendance';
import { employeeService } from '../../services/employees';

/**
 * Loads today's overview, plus the employee directory (manual entry, HR roles only)
 * and the monthly calendar (roles that may view it). The API enforces the same rules.
 */
export function useAttendanceData(role, canViewCalendar) {
  const overview = useAsync(
    () => attendanceService.overview(),
    []
  );
  const { data: directory } = useAsync(
    () => (['hr_manager', 'company_admin'].includes(role)
      ? employeeService.list({ perPage: 200 })
      : Promise.resolve([])),
    [role],
  );
  const { data: calendarData } = useAsync(
    () => (canViewCalendar ? attendanceService.calendar() : Promise.resolve(null)),
    [canViewCalendar],
  );
  return { overview, directory, calendarData };
}

/** Search, status and department filters over today's records. */
export function useAttendanceFilters(records) {
  const [query, setQuery] = useState('');
  const [status, setStatus] = useState('All');
  const [department, setDepartment] = useState('All');

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return records.filter((r) => {
      const matchQ = !q || r.name.toLowerCase().includes(q) || (r.department || '').toLowerCase().includes(q);
      const matchS = status === 'All' || r.status === status;
      const matchD = department === 'All' || r.department === department;
      return matchQ && matchS && matchD;
    });
  }, [records, query, status, department]);

  return { query, setQuery, status, setStatus, department, setDepartment, filtered };
}
