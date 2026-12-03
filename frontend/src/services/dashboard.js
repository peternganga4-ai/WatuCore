import http from './http';
import { arrayResponse } from './arrayResponse';
const palette = ['#5B2BEF', '#A78BFA', '#241B63', '#F59E0B', '#16A36A', '#3B82F6', '#EF4444', '#8B7FE8'];
export const dashboardService = {
  hrSummary: async () => {
    const { data } = await http.get('/dashboard/summary');
    return { totalEmployees: data.headcount?.total || 0, totalEmployeesChange: data.headcount?.change,
      attendanceRate: data.attendance?.rate || 0, attendanceRateChange: null,
      pendingLeave: data.leave?.pending || 0, pendingLeaveChange: null,
      // null when the API withholds payroll figures from this role (never shown as Ksh 0).
      monthlyPayroll: data.payroll?.gross ?? null, monthlyPayrollChange: null };
  },
  headcount: async () => arrayResponse((await http.get('/dashboard/headcount')).data, 'Dashboard headcount').map((row, index) => ({ ...row, color: palette[index % palette.length] })),
  employmentMix: async () => arrayResponse((await http.get('/dashboard/employment-mix')).data, 'Dashboard employment mix').map((row, index) => ({ ...row, color: palette[index % palette.length] })),
  activity: async () => arrayResponse((await http.get('/dashboard/activity')).data, 'Dashboard activity').map((row) => ({ ...row, type: (row.action || '').split('.')[0], title: row.summary || row.action, detail: row.summary || '', actor: row.actor || 'System' })),
  events: async () => arrayResponse((await http.get('/dashboard/events')).data, 'Dashboard events'),
  employeeSummary: async () => (await http.get('/dashboard/employee')).data,
};
