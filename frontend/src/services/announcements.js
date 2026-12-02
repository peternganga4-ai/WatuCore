import http from './http';

// Announcement management (HR managers and company admins; the API enforces it).
export const announcementService = {
  create: async (payload) => (await http.post('/announcements', payload)).data,
  update: async (id, payload) => (await http.patch(`/announcements/${id}`, payload)).data,
  publish: async (id) => (await http.post(`/announcements/${id}/publish`)).data,
  remove: async (id) => (await http.delete(`/announcements/${id}`)).data,
};
