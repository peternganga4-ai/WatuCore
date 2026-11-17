import http from './http';
import { arrayResponse } from './arrayResponse';
export const recruitmentService = {
  jobs: async (params = {}) => arrayResponse((await http.get('/jobs', { params })).data, 'Recruitment jobs'),
  applications: async (params = {}) => arrayResponse((await http.get('/applications', { params })).data, 'Recruitment applications'),
  interviews: async (params = {}) => arrayResponse((await http.get('/interviews', { params })).data, 'Recruitment interviews'),
  moveStage: async (candidateId, stage) => (await http.patch(`/applications/${candidateId}`, { stage })).data,
  createJob: async (payload) => (await http.post('/jobs', payload)).data,
  createInterview: async (payload) => (await http.post('/interviews', payload)).data,
  pipeline: async (params = {}) => (await http.get('/applications/pipeline', { params })).data,
};
