/**
 * Turns an audit entry's allow-listed `details` into display rows.
 * Only the eight day-snapshot fields below are ever read; any other key is ignored,
 * so stored metadata the API did not mean to show can never reach the screen.
 * Pure: the response is read, never changed.
 */

export const EMPTY = '—';

export const SNAPSHOT_FIELDS = [
  { key: 'checkIn', label: 'Check-in' },
  { key: 'checkOut', label: 'Check-out' },
  { key: 'status', label: 'Status' },
  { key: 'hours', label: 'Hours worked' },
  { key: 'overtime', label: 'Overtime (hours)' },
  { key: 'lateMin', label: 'Minutes late' },
  { key: 'source', label: 'Source' },
  { key: 'note', label: 'Note' },
];

const isPlainObject = (value) =>
  value !== null && typeof value === 'object' && !Array.isArray(value);

/** Text or a finite number as shown; anything else (missing, empty, nested) is a dash. */
export function displayValue(value) {
  if (typeof value === 'number') return Number.isFinite(value) ? String(value) : EMPTY;
  if (typeof value === 'string' && value.trim()) return value;
  return EMPTY;
}

/** A trimmed, non-empty reason, or null. */
export function reasonText(reason) {
  return typeof reason === 'string' && reason.trim() ? reason.trim() : null;
}

/** One row per snapshot field; `before` is null throughout for a new entry. */
export function snapshotRows(before, after) {
  const previous = isPlainObject(before) ? before : null;
  const current = isPlainObject(after) ? after : {};
  return SNAPSHOT_FIELDS.map(({ key, label }) => {
    const shownAfter = displayValue(current[key]);
    const shownBefore = previous ? displayValue(previous[key]) : null;
    return { key, label, before: shownBefore, after: shownAfter,
      changed: previous !== null && shownBefore !== shownAfter };
  });
}

/**
 * The display model for `details`, or null when there is nothing to show
 * (details null, not an object, or without an `after` snapshot).
 */
export function auditDetailView(details) {
  if (!isPlainObject(details) || !isPlainObject(details.after)) return null;
  const isNew = !isPlainObject(details.before);
  const rows = snapshotRows(isNew ? null : details.before, details.after);
  return {
    isNew,
    reason: reasonText(details.reason),
    rows,
    changedCount: rows.filter((row) => row.changed).length,
  };
}
