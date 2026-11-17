import http from './http';
import { arrayResponse } from './arrayResponse';
const items = (result) => arrayResponse(result, 'Employee list');
export const employeeService = {
  list: async (params = {}) => items((await http.get('/employees', { params })).data),
  get: async (id) => (await http.get(`/employees/${id}`)).data,
  create: async (payload) => (await http.post('/employees', payload)).data,
  update: async (id, payload) => (await http.patch(`/employees/${id}`, payload)).data,
  deactivate: async (id, payload = {}) => (await http.post(`/employees/${id}/deactivate`, payload)).data,
  departments: async () => items((await http.get('/departments')).data),
  positions: async (departmentId) => items((await http.get('/positions', { params: { departmentId } })).data),
  growth: async () => arrayResponse((await http.get('/analytics/employee-growth')).data, 'Employee growth'),
};
