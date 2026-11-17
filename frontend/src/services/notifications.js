import http from './http';
import { arrayResponse } from './arrayResponse';
export const notificationService = {
  list: async () => {
    const rows = arrayResponse((await http.get('/notifications')).data, 'Notifications');
    const categories = { leave: 'Leave', leave_request: 'Leave', payroll: 'Payroll', attendance: 'Attendance', performance: 'Performance', announcement: 'Announcements', system: 'System' };
    return rows.map((row) => ({
      ...row,
      category: categories[String(row.type || '').toLowerCase()] || 'Other',
      body: row.message || row.body || '',
      important: Boolean(row.important),
    }));
  },
  preferences: async () => (await http.get('/notifications/preferences')).data,
  savePreferences: async (channels) => (await http.patch('/notifications/preferences', { channels })).data,
  announcements: async () => arrayResponse((await http.get('/announcements')).data, 'Announcements').map((row) => ({ ...row, date: row.published })),
  markRead: async (id) => (await http.patch(`/notifications/${id}`, { read: true })).data,
  markAllRead: async () => (await http.post('/notifications/read-all')).data,
  remove: async (id) => (await http.delete(`/notifications/${id}`)).data,
};
