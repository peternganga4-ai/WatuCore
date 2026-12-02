import http from './http';
import { arrayResponse } from './arrayResponse';

const CATEGORIES = {
  leave: 'Leave', leave_request: 'Leave', payroll: 'Payroll', attendance: 'Attendance',
  performance: 'Performance', announcement: 'Announcements', system: 'System',
  account: 'Account', security: 'Security',
};

// Unknown notification types fall into "Other" instead of breaking the filters.
const toItem = (row) => ({
  ...row,
  category: CATEGORIES[String(row.type || '').toLowerCase()] || 'Other',
  body: row.message || row.body || '',
  important: Boolean(row.important),
});

export const notificationService = {
  list: async () => arrayResponse((await http.get('/notifications')).data, 'Notifications').map(toItem),
  /** Latest items plus the server's exact unread count (not limited to the items returned). */
  inbox: async () => {
    const data = (await http.get('/notifications')).data;
    const items = arrayResponse(data, 'Notifications').map(toItem);
    const unread = Number.isFinite(data?.unread) ? data.unread : items.filter((n) => !n.read).length;
    return { items, unread };
  },
  preferences: async () => (await http.get('/notifications/preferences')).data,
  savePreferences: async (channels) => (await http.patch('/notifications/preferences', { channels })).data,
  announcements: async () => arrayResponse((await http.get('/announcements')).data, 'Announcements')
    .map((row) => ({ ...row, date: row.published })),
  markRead: async (id) => (await http.patch(`/notifications/${id}`, { read: true })).data,
  markAllRead: async () => (await http.post('/notifications/read-all')).data,
  remove: async (id) => (await http.delete(`/notifications/${id}`)).data,
};
