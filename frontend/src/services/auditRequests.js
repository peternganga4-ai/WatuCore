/**
 * Request pieces for the company audit endpoints, kept pure so they can be tested.
 * No company id is ever sent: the API scopes every audit request to the signed-in user.
 */

/** Query parameters for GET /admin/audit-logs: only page, perPage, q and action. */
export function auditLogsParams({ page, perPage, q, action } = {}) {
  const params = {};
  if (Number.isInteger(page) && page > 0) params.page = page;
  if (Number.isInteger(perPage) && perPage > 0) params.perPage = perPage;
  if (typeof q === 'string' && q.trim()) params.q = q.trim();
  if (typeof action === 'string' && action.trim()) params.action = action.trim();
  return params;
}

/** Path for one audit entry; only a positive whole-number id is accepted. */
export function auditLogDetailPath(id) {
  const value = typeof id === 'string' && /^\d+$/.test(id) ? Number(id) : id;
  if (!Number.isSafeInteger(value) || value < 1) {
    throw new TypeError('An audit entry id must be a positive whole number.');
  }
  return `/admin/audit-logs/${value}`;
}
