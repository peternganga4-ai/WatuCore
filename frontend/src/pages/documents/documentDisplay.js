// Display helpers for documents and requests. Statuses come from the API.

export const DOCUMENT_TONES = {
  Uploaded: 'info', Approved: 'success', Rejected: 'danger', Replaced: 'neutral',
};
export const REQUEST_TONES = {
  Requested: 'warning', Submitted: 'info', Completed: 'success', Cancelled: 'neutral',
};

/** Human file size, e.g. 1.4 MB. */
export function fileSize(bytes) {
  if (!Number.isFinite(bytes) || bytes < 0) return '—';
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(0)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

/**
 * Whether to offer "Replace" on the employee's own document. Mirrors the API
 * (own Uploaded/Rejected file in an employee-uploadable category); the API decides.
 */
export function canReplace(document, categories) {
  const category = categories.find((c) => c.id === document.categoryId);
  return ['Uploaded', 'Rejected'].includes(document.status) && !!category?.employeeUploadable;
}

/** Requests still waiting for the employee, oldest due first. */
export function openRequests(requests) {
  return requests.filter((r) => r.status === 'Requested')
    .sort((a, b) => (a.dueDate || '9999').localeCompare(b.dueDate || '9999'));
}
