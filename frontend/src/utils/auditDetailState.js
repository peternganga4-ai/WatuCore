/**
 * State for the audit entry popup: closed, loading, error or ready. Pure apart from
 * the request controller, which takes the fetch function as an argument.
 * Change details come only from auditDetailView, which owns the field allow-list.
 */
import { auditDetailView } from './auditDetails.js';
import { createLatestGate } from './auditLogResult.js';
import { dateShort, time } from './format.js';
import { ROLE_LABELS } from './permissions.js';

export const CLOSED = Object.freeze({ status: 'closed', row: null, entry: null, error: null });
const MISMATCH = 'The audit entry returned did not match the one selected.';
const DEFAULT_ERROR = 'The audit entry could not be loaded.';
const EMPTY = '—';

/** The list row is shown straight away while the full entry loads. */
export const openFor = (row) => ({ status: 'loading', row, entry: null, error: null });

export const failedFor = (state, error) => (state.row
  ? { status: 'error', row: state.row, entry: null, error: error?.message || DEFAULT_ERROR }
  : CLOSED);

/** A reply counts only when it is the entry that was selected. */
export function received(state, data) {
  if (!state.row) return CLOSED;
  if (!data || typeof data !== 'object' || data.id !== state.row.id) {
    return failedFor(state, { message: MISMATCH });
  }
  return { status: 'ready', row: state.row, entry: data, error: null };
}

/** closed | loading | error | no-details | details */
export function detailBodyView(state) {
  if (state.status !== 'ready') return state.status;
  return auditDetailView(state.entry.details) ? 'details' : 'no-details';
}

export const changesFor = (state) =>
  (state.status === 'ready' ? auditDetailView(state.entry.details) : null);

const text = (value) => (typeof value === 'string' && value.trim() ? value : EMPTY);

/** Exactly seven labelled fields; ids, IP, meta and anything else are never read. */
export function entryFields(entry) {
  const source = entry && typeof entry === 'object' ? entry : {};
  const when = source.time ? `${dateShort(source.time)} ${time(source.time)}` : EMPTY;
  return [
    { label: 'Time', value: when },
    { label: 'Actor', value: text(source.actor) === EMPTY ? 'System' : source.actor },
    { label: 'Role', value: ROLE_LABELS[source.role] || text(source.role) },
    { label: 'Action', value: text(source.action) },
    { label: 'Resource', value: text(source.resource) },
    { label: 'Summary', value: text(source.summary) },
    { label: 'Status', value: text(source.status) },
  ];
}

/**
 * The request lifecycle: each load takes a ticket, and only the newest ticket may
 * publish. Closing, opening another entry or disposing makes older replies stale.
 */
export function createDetailController(fetchDetail, publish) {
  const gate = createLatestGate();
  let state = CLOSED;
  const set = (next) => {
    state = next;
    publish(next);
  };
  const load = (row) => {
    const ticket = gate.next();
    set(openFor(row));
    return Promise.resolve()
      .then(() => fetchDetail(row.id))
      .then((data) => ({ data }), (error) => ({ error: error || {} }))
      .then(({ data, error }) => {
        if (gate.isCurrent(ticket)) set(error ? failedFor(state, error) : received(state, data));
      });
  };
  return {
    open: (row) => (row && row.id != null ? load(row) : Promise.resolve()),
    retry: () => (state.row ? load(state.row) : Promise.resolve()),
    close: () => {
      gate.next();
      set(CLOSED);
    },
    dispose: () => {
      gate.next();
    },
  };
}
