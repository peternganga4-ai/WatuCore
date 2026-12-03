import { useMemo } from 'react';
import useAsync from '../../../hooks/useAsync';
import { employeeService } from '../../../services/employees';
import { attendanceService } from '../../../services/attendance';
import { leaveService } from '../../../services/leave';
import { performanceService } from '../../../services/performance';
import { sectionResult, visibleTabs } from './profileSections';

/**
 * Loads one employee with their attendance, leave and reviews. The API decides
 * which fields the caller may see (salary and personal details are role-scoped).
 */
export function useEmployeeProfile(id) {
  const result = useAsync(async () => {
    const [employee, ...sections] = await Promise.allSettled([
      employeeService.get(id),
      attendanceService.historyWithSummary(id),
      leaveService.requests({ scope: 'all', employeeRef: id }),
      performanceService.reviews({ employeeRef: id }),
    ]);
    if (employee.status === 'rejected') throw employee.reason;
    const [attendance, leave, performance] = sections.map(sectionResult);
    // A refused attendance section yields rows = [] (no history, no summary).
    return {
      employee: employee.value,
      attendance: attendance.rows.history || [], attendanceSummary: attendance.rows.summary || null,
      leave: leave.rows, performance: performance.rows,
      allowed: { attendance: attendance.allowed, leave: leave.allowed, performance: performance.allowed },
    };
  }, [id]);

  const { data } = result;
  const tabs = useMemo(
    () => visibleTabs([
      { value: 'overview', label: 'Overview' },
      { value: 'employment', label: 'Employment' },
      { value: 'attendance', label: 'Attendance', count: data?.attendance?.length },
      { value: 'leave', label: 'Leave', count: data?.leave?.length },
      { value: 'performance', label: 'Performance', count: data?.performance?.length },
      { value: 'documents', label: 'Documents' },
    ], data?.allowed),
    [data]
  );
  return { ...result, tabs };
}
