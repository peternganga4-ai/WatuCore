import { useMemo } from 'react';
import useAsync from '../../../hooks/useAsync';
import { employeeService } from '../../../services/employees';
import { attendanceService } from '../../../services/attendance';
import { leaveService } from '../../../services/leave';
import { performanceService } from '../../../services/performance';

/**
 * Loads one employee with their attendance, leave and reviews. The API decides
 * which fields the caller may see (salary and personal details are role-scoped).
 */
export function useEmployeeProfile(id) {
  const result = useAsync(async () => {
    const [employee, attendance, leave, performance] = await Promise.all([
      employeeService.get(id),
      attendanceService.records({ employeeId: id }),
      leaveService.requests({ scope: 'all', employeeRef: id }),
      performanceService.reviews({ employeeRef: id }),
    ]);
    return { employee, attendance: attendance || [], leave: leave || [], performance: performance || [] };
  }, [id]);

  const { data } = result;
  const tabs = useMemo(
    () => [
      { value: 'overview', label: 'Overview' },
      { value: 'employment', label: 'Employment' },
      { value: 'attendance', label: 'Attendance', count: data?.attendance?.length },
      { value: 'leave', label: 'Leave', count: data?.leave?.length },
      { value: 'performance', label: 'Performance', count: data?.performance?.length },
      { value: 'documents', label: 'Documents' },
    ],
    [data]
  );
  return { ...result, tabs };
}
