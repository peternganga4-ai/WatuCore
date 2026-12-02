import http from './http';
import { arrayResponse } from './arrayResponse';
import { MULTIPART, uploadForm } from './multipart';

/** Attendance corrections, profile change requests and profile photos. */
export const selfService = {
  corrections: async (params = {}) =>
    arrayResponse((await http.get('/attendance/corrections', { params })).data, 'Corrections'),
  requestCorrection: async (payload) => (await http.post('/attendance/corrections', payload)).data,
  decideCorrection: async (id, decision, note) =>
    (await http.post(`/attendance/corrections/${id}/decision`, { decision, note })).data,
  cancelCorrection: async (id) => (await http.post(`/attendance/corrections/${id}/cancel`)).data,
  changeFields: async () =>
    arrayResponse((await http.get('/profile-change-requests/fields')).data, 'Change fields'),
  changeRequests: async (params = {}) => arrayResponse(
    (await http.get('/profile-change-requests', { params })).data, 'Change requests'),
  requestChange: async (payload) => (await http.post('/profile-change-requests', payload)).data,
  decideChange: async (id, decision, note) =>
    (await http.post(`/profile-change-requests/${id}/decision`, { decision, note })).data,
  cancelChange: async (id) => (await http.post(`/profile-change-requests/${id}/cancel`)).data,
  photo: async (employeeRef) =>
    (await http.get(`/employees/${employeeRef}/photo`, { responseType: 'blob' })).data,
  setPhoto: async (employeeRef, file) =>
    (await http.put(`/employees/${employeeRef}/photo`, uploadForm(file), MULTIPART)).data,
  removePhoto: async (employeeRef) => (await http.delete(`/employees/${employeeRef}/photo`)).data,
};
