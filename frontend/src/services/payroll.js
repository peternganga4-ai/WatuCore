import http from './http';
import { arrayResponse, objectResponse } from './arrayResponse';
export const payrollService = {
  runs: async () => arrayResponse((await http.get('/payroll/runs')).data, 'Payroll runs'),
  myPayslips: async () => arrayResponse((await http.get('/payroll/me')).data, 'Payslips'),
  register: async (periodId) => {
    const data = objectResponse((await http.get(`/payroll/runs/${encodeURIComponent(periodId)}/register`)).data, 'Payroll register');
    return { ...data, rows: arrayResponse(data.rows, 'Payroll register rows') };
  },
  trend: async () => arrayResponse((await http.get('/payroll/trend')).data, 'Payroll trend'),
  deductions: async () => arrayResponse((await http.get('/payroll/deductions')).data, 'Payroll deductions'),
  totals: async () => (await http.get('/payroll/current/totals')).data,
  payslip: async (employeeId, period) => {
    const path = employeeId ? `/employees/${encodeURIComponent(employeeId)}/payslips/${encodeURIComponent(period)}` : `/payroll/me/${encodeURIComponent(period)}`;
    return (await http.get(path)).data;
  },
  process: async (payload) => (await http.post('/payroll/runs', payload)).data,
  approve: async (id) => (await http.post(`/payroll/runs/${id}/approve`)).data,
  markPaid: async (id) => (await http.post(`/payroll/runs/${id}/mark-paid`)).data,
};
