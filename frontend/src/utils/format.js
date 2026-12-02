// Whole shillings by default: payroll rounds amounts on the server.
export const currency = (value, code = 'KES', max = 0) =>
  new Intl.NumberFormat('en-KE', {
    style: 'currency',
    currency: code,
    maximumFractionDigits: max,
  }).format(Number(value) || 0);

export const compactNumber = (value) =>
  new Intl.NumberFormat('en', { notation: 'compact', maximumFractionDigits: 1 }).format(
    Number(value) || 0
  );

export const number = (value) => new Intl.NumberFormat('en').format(Number(value) || 0);

export const percent = (value, digits = 1) => `${Number(value || 0).toFixed(digits)}%`;

export const dateShort = (iso) => {
  if (!iso) return '—';
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return '—';
  return d.toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: 'numeric' });
};

export const dateLong = (iso) =>
  iso
    ? new Date(iso).toLocaleDateString('en-GB', {
        weekday: 'short',
        day: 'numeric',
        month: 'long',
        year: 'numeric',
      })
    : '—';

export const time = (iso) =>
  iso ? new Date(iso).toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' }) : '—';

export const relative = (iso) => {
  if (!iso) return '—';
  const diff = Date.now() - new Date(iso).getTime();
  const mins = Math.round(diff / 60000);
  if (mins < 1) return 'just now';
  if (mins < 60) return `${mins}m ago`;
  const hrs = Math.round(mins / 60);
  if (hrs < 24) return `${hrs}h ago`;
  const days = Math.round(hrs / 24);
  if (days < 30) return `${days}d ago`;
  return dateShort(iso);
};

export const initials = (name = '') =>
  name
    .split(' ')
    .filter(Boolean)
    .slice(0, 2)
    .map((n) => n[0].toUpperCase())
    .join('');

// UTC date: between midnight and 03:00 in Nairobi this is still yesterday.
export const todayISO = () => new Date().toISOString().slice(0, 10);
