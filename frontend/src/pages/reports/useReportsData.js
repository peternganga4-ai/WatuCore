import useAsync from '../../hooks/useAsync';
import { dashboardService } from '../../services/dashboard';
import { attendanceService } from '../../services/attendance';
import { payrollService } from '../../services/payroll';
import { leaveService } from '../../services/leave';
import { employeeService } from '../../services/employees';

/**
 * Loads the reports for a role: payroll officers get payroll only, department
 * managers get their department (the API scopes the rows), HR and admins get everything.
 */
export function useReportsData(role) {
  return useAsync(async () => {
    if (role === 'payroll_officer') {
      const [runs, payroll] = await Promise.all([payrollService.runs(), payrollService.trend()]);
      return { mode: 'payroll', runs, payroll };
    }
    const [
      summary, headcount, attendance, leave, people, growth, attendanceTrend, leaveTrend,
    ] = await Promise.all([
      dashboardService.hrSummary(),
      dashboardService.headcount(),
      attendanceService.overview(),
      leaveService.requests({ scope: 'all', perPage: 200 }),
      employeeService.list({ perPage: 200 }),
      employeeService.growth(),
      attendanceService.rateTrend(),
      leaveService.usage(),  // approved, pending and rejected days per month
    ]);
    if (role === 'dept_manager') {
      return {
        mode: 'department', summary, headcount, attendance, leave, people, growth,
        attendanceTrend, leaveTrend,
      };
    }
    const [payroll, runs] = await Promise.all([payrollService.trend(), payrollService.runs()]);
    return {
      mode: 'hr', summary, headcount, attendance, payroll, runs, leave, people, growth,
      attendanceTrend, leaveTrend,
    };
  }, [role]);
}
