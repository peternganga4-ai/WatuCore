import useAsync from '../../../hooks/useAsync';
import { dashboardService } from '../../../services/dashboard';
import { attendanceService } from '../../../services/attendance';
import { leaveService } from '../../../services/leave';
import { performanceService } from '../../../services/performance';

function listOrEmpty(value, label) {
  if (Array.isArray(value)) return value;
  throw new TypeError(`${label} response must be an array.`);
}

/** Loads the signed-in employee's own summary, attendance, leave and goals. */
export function useEmployeeDashboard(employeeId) {
  return useAsync(async () => {
    const [summary, attendance, leave, goals] = await Promise.all([
      dashboardService.employeeSummary(),
      attendanceService.history(employeeId),
      leaveService.requests(),
      performanceService.goals(employeeId),
    ]);
    return {
      summary,
      // The attendance endpoint already scopes history to this employee.
      // Its history rows omit employeeId, so do not filter them a second time.
      attendance: listOrEmpty(attendance, 'Attendance history'),
      leave: listOrEmpty(leave, 'Leave requests'),
      goals: listOrEmpty(goals, 'Performance goals'),
    };
  }, [employeeId]);
}
