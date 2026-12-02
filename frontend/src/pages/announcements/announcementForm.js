// Pure helpers for the announcement editor. Client checks are for usability only:
// the API re-validates the audience against the author's own organisation.
import { ROLES } from '../../utils/constants.js';

export const AUDIENCE_OPTIONS = [
  { value: 'all', label: 'Everyone in the organisation' },
  { value: 'department', label: 'A department' },
  { value: 'role', label: 'A role' },
  { value: 'employee', label: 'One employee' },
];
export const ROLE_OPTIONS = ROLES.filter((r) => r.id !== 'super_admin')
  .map((r) => ({ value: r.id, label: r.label }));
export const STATUS_TONES = { Draft: 'neutral', Published: 'success', Expired: 'warning', Scheduled: 'info' };

/** Today's date as YYYY-MM-DD in the browser's local time zone. */
export function todayIso(now = new Date()) {
  const pad = (n) => String(n).padStart(2, '0');
  return `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`;
}

export function emptyForm() {
  return { title: '', body: '', category: 'General', audience: 'all', audienceRef: '', expiresOn: '',
    interactionsEnabled: true, requiresAcknowledgement: false };
}

export function formFromAnnouncement(item) {
  return { title: item.title || '', body: item.body || '', category: item.category || 'General',
    audience: item.audience || 'all', audienceRef: item.audienceRef || '', expiresOn: item.expiresOn || '',
    interactionsEnabled: item.interactionsEnabled !== false,
    requiresAcknowledgement: !!item.requiresAcknowledgement };
}

/** Field errors ({} when valid). A targeted audience always needs a target. */
export function validateAnnouncement(form, today = todayIso()) {
  const errors = {};
  if ((form.title || '').trim().length < 3) errors.title = 'Give the announcement a title (3+ characters).';
  if ((form.body || '').trim().length < 3) errors.body = 'Write the message (3+ characters).';
  if (!AUDIENCE_OPTIONS.some((o) => o.value === form.audience)) errors.audience = 'Choose who should see it.';
  if (form.audience !== 'all' && !form.audienceRef) errors.audienceRef = 'Choose the recipient.';
  const knownRole = ROLE_OPTIONS.some((o) => o.value === form.audienceRef);
  if (form.audience === 'role' && form.audienceRef && !knownRole) {
    errors.audienceRef = 'Choose a valid role.';
  }
  if (form.expiresOn && form.expiresOn < today) errors.expiresOn = 'The expiry date cannot be in the past.';
  return errors;
}

/** API payload. "Everyone" never sends a target, so a stale choice cannot narrow or widen it. */
export function toPayload(form, { publish } = {}) {
  const payload = {
    title: form.title.trim(), body: form.body.trim(), category: form.category || 'General',
    audience: form.audience, audienceRef: form.audience === 'all' ? null : String(form.audienceRef),
    expiresOn: form.expiresOn || null,
    interactionsEnabled: form.interactionsEnabled !== false,
    requiresAcknowledgement: !!form.requiresAcknowledgement,
  };
  if (publish !== undefined) payload.publish = publish;
  return payload;
}

/** Human description of an announcement's audience, using the loaded tenant lookups. */
export function audienceLabel(item, { departments = [], employees = [] } = {}) {
  const ref = String(item.audienceRef ?? '');
  if (item.audience === 'all') return 'Everyone';
  if (item.audience === 'department') {
    return `Department: ${departments.find((d) => String(d.id) === ref)?.name || 'unknown'}`;
  }
  if (item.audience === 'role') return `Role: ${ROLE_OPTIONS.find((r) => r.value === ref)?.label || ref}`;
  if (item.audience === 'employee') {
    return `Employee: ${employees.find((e) => String(e.id) === ref)?.name || 'unknown'}`;
  }
  return 'Unknown audience';
}
