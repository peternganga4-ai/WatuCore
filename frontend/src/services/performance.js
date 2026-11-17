import http from './http';
import { arrayResponse, objectResponse } from './arrayResponse';
export const performanceService = {
  mine: async () => objectResponse((await http.get('/performance/me')).data, 'My performance'),
  reviews: async (params = {}) => arrayResponse((await http.get('/performance/reviews', { params })).data, 'Performance reviews'),
  byDepartment: async () => arrayResponse((await http.get('/performance/departments')).data, 'Performance departments'),
  trend: async () => arrayResponse((await http.get('/performance/trend')).data, 'Performance trend'),
  competencies: async () => arrayResponse((await http.get('/performance/competencies')).data, 'Performance competencies'),
  goals: async (employeeId) => arrayResponse((await http.get(`/employees/${employeeId}/goals`)).data, 'Performance goals'),
  createGoal: async (payload) => (await http.post('/performance/goals', payload)).data,
  updateGoal: async (id, payload) => (await http.patch(`/performance/goals/${id}`, payload)).data,
  cycles: async () => arrayResponse((await http.get('/performance/cycles')).data, 'Performance cycles'),
};
