import http from './http';
import { arrayResponse } from './arrayResponse';
const items = (result) => arrayResponse(result, 'Leave list');
export const leaveService = {
  list: async (params = {}) => items((await http.get('/leave-requests', { params })).data),
  requests: async (params = {}) => items((await http.get('/leave-requests', { params })).data),
  types: async () => items((await http.get('/leave-types')).data),
  balances: async (employeeId) => items((await http.get(employeeId ? `/employees/${employeeId}/leave-balances` : '/leave-balances')).data),
  usage: async () => (await http.get('/leave/usage')).data,
  apply: async (payload) => (await http.post('/leave-requests', payload)).data,
  decide: async (id, decision, comment) => (await http.patch(`/leave-requests/${id}`, { decision, comment })).data,
  cancel: async (id) => (await http.delete(`/leave-requests/${id}`)).data,
  pending: async () => items((await http.get('/leave-requests/pending')).data),
  calendar: async (params = {}) => (await http.get('/leave/calendar', { params })).data,
  trend: async (year = new Date().getFullYear()) => arrayResponse((await http.get('/leave/trend', { params: { year } })).data, 'Leave trend'),
};
