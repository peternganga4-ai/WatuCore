import http from './http';
import { arrayResponse } from './arrayResponse';
import { MULTIPART, uploadForm } from './multipart';

const list = (label) => (response) => arrayResponse(response.data, label);

/**
 * Employee documents. The API decides who may list, upload, download or review;
 * files are fetched as blobs through the authenticated client (no public URLs).
 */
export const documentService = {
  categories: async () => list('Document categories')(await http.get('/document-categories')),
  saveCategory: async (payload, id) => (id
    ? await http.patch(`/document-categories/${id}`, payload)
    : await http.post('/document-categories', payload)).data,
  forEmployee: async (employeeRef) =>
    list('Employee documents')(await http.get(`/employees/${employeeRef}/documents`)),
  upload: async (employeeRef, file, fields = {}) => (await http.post(
    `/employees/${employeeRef}/documents`, uploadForm(file, fields), MULTIPART)).data,
  download: async (id) =>
    (await http.get(`/documents/${id}/download`, { responseType: 'blob' })).data,
  review: async (id, decision, note) =>
    (await http.post(`/documents/${id}/review`, { decision, note })).data,
  remove: async (id) => (await http.delete(`/documents/${id}`)).data,
  requests: async (params = {}) =>
    list('Document requests')(await http.get('/document-requests', { params })),
  request: async (payload) => (await http.post('/document-requests', payload)).data,
  cancelRequest: async (id) => (await http.post(`/document-requests/${id}/cancel`)).data,
};
