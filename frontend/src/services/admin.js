import http from './http';
import { arrayResponse, objectResponse } from './arrayResponse';
import { auditLogDetailPath, auditLogsParams } from './auditRequests';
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
  // This company's audit trail, as served: { items, pagination }.
  companyAuditLogs: async (filters) => objectResponse(
    (await http.get('/admin/audit-logs', { params: auditLogsParams(filters) })).data, 'Company audit logs'),
  // One entry with its allow-listed `details` (null when none are recorded).
  auditLogDetail: async (id) =>
    objectResponse((await http.get(auditLogDetailPath(id))).data, 'Audit log detail'),
  integrations: async () => arrayResponse((await http.get('/admin/integrations')).data, 'Integrations'),
  tenants: async () => arrayResponse((await http.get('/platform/tenants')).data, 'Tenants'),
  // The API does not measure uptime, so it is null rather than an invented figure.
  platformStats: async () => { const { data } = await http.get('/platform/stats'); return { ...data, uptime: null }; },
  revenue: async () => arrayResponse((await http.get('/platform/revenue')).data, 'Revenue trend'),
  setTenantStatus: async (id, status) => (await http.patch(`/platform/tenants/${id}/status`, { status })).data,
};
