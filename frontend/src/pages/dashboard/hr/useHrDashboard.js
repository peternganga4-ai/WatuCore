import useAsync from '../../../hooks/useAsync';
import { dashboardService } from '../../../services/dashboard';
import { attendanceService } from '../../../services/attendance';

/**
 * Loads the HR dashboard. Attendance and audit widgets are only requested for
 * roles that may see them (the API enforces the same permissions).
 */
export function useHrDashboard(role) {
  return useAsync(async () => {
    const canViewAttendance = ['company_admin', 'hr_manager', 'dept_manager'].includes(role);
    const canViewAudit = ['company_admin', 'hr_manager'].includes(role);
    const [stats, headcount, mix, activity, events, trend, rateTrend] = await Promise.all([
      dashboardService.hrSummary(),
      dashboardService.headcount(),
      dashboardService.employmentMix(),
      canViewAudit ? dashboardService.activity() : Promise.resolve([]),
      dashboardService.events(),
      canViewAttendance ? attendanceService.weeklyTrend() : Promise.resolve([]),
      canViewAttendance ? attendanceService.rateTrend() : Promise.resolve([]),
    ]);
    return { stats, headcount, mix, activity, events, trend, rateTrend, canViewAttendance, canViewAudit };
  }, [role]);
}
