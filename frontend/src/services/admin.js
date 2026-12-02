import http from './http';
import { arrayResponse } from './arrayResponse';
export const adminService = {
  users: async () => arrayResponse((await http.get('/admin/users')).data, 'Admin users'),
  roles: async () => arrayResponse((await http.get('/admin/roles')).data, 'Admin roles'),
  inviteUser: async (payload) => (await http.post('/admin/users', payload)).data,
  updateUser: async (id, payload) => (await http.patch('/admin/users/' + id, payload)).data,
  deactivateUser: async (id) => (await http.delete('/admin/users/' + id)).data,
  resendInvitation: async (id) =>
    (await http.post('/admin/users/' + id + '/resend-invitation')).data,
  // This tenant's active employees without a login (minimal fields), for linking.
  linkableEmployees: async () =>
    arrayResponse((await http.get('/admin/linkable-employees')).data, 'Linkable employees'),
  // Reshaped for the shared log table: summary first, failures highlighted.
  auditLogs: async () => arrayResponse((await http.get('/platform/audit-logs')).data, 'Platform audit logs').map((row) => ({
    ...row,
    action: row.summary || row.action,
    target: row.resource ? row.resource + (row.resourceId ? ' #' + row.resourceId : '') : '—',
    severity: row.status === 'failure' ? 'danger' : 'neutral',
  })),
  integrations: async () => arrayResponse((await http.get('/admin/integrations')).data, 'Integrations'),
  tenants: async () => arrayResponse((await http.get('/platform/tenants')).data, 'Tenants'),
  // The API does not measure uptime, so it is null rather than an invented figure.
  platformStats: async () => { const { data } = await http.get('/platform/stats'); return { ...data, uptime: null }; },
  revenue: async () => arrayResponse((await http.get('/platform/revenue')).data, 'Revenue trend'),
  setTenantStatus: async (id, status) => (await http.patch(`/platform/tenants/${id}/status`, { status })).data,
};
