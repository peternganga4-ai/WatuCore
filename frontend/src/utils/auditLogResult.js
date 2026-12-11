/**
 * Response handling for the company audit log: newest-request-wins, the page read
 * from the API's { items, pagination }, and which screen state to show. Pure.
 */

/** Each request takes a ticket; only the latest ticket may write its result. */
export function createLatestGate() {
  let latest = 0;
  return {
    next: () => {
      latest += 1;
      return latest;
    },
    isCurrent: (ticket) => ticket === latest,
  };
}

const count = (value, fallback) =>
  (Number.isInteger(value) && value >= 0 ? value : fallback);

/** Items as served (never reshaped) plus pagination with safe numbers. */
export function readAuditPage(data) {
  if (!data || !Array.isArray(data.items)) {
    throw new TypeError('The audit log response did not contain a list of entries.');
  }
  const meta = data.pagination || {};
  const perPage = Math.max(1, count(meta.perPage, data.items.length || 1));
  const total = count(meta.total, data.items.length);
  return {
    items: data.items,
    pagination: {
      page: Math.max(1, count(meta.page, 1)),
      perPage,
      total,
      pages: Math.max(1, count(meta.pages, Math.ceil(total / perPage))),
    },
  };
}

/** While a request runs nothing from an earlier query is kept. */
export const LOADING = Object.freeze({ status: 'loading', items: [], pagination: null, error: null });

export const loaded = (data) => ({ status: 'ready', ...readAuditPage(data), error: null });

export const failed = (error) => ({
  status: 'error', items: [], pagination: null,
  error: error?.message || 'The audit log could not be loaded.',
});

/** loading | error | empty | no-match | ready. An empty later page offers the way back too. */
export function auditListView(result, query) {
  if (result.status === 'loading' || result.status === 'error') return result.status;
  if (result.items.length) return 'ready';
  return query.q || query.action || query.page > 1 ? 'no-match' : 'empty';
}
