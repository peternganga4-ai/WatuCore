/**
 * Reaction times. The API sends UTC ISO strings; they are shown in the company's
 * time zone (from the API), defaulting to Africa/Nairobi when it is missing or invalid.
 * Calendar words such as "Yesterday" use that zone's calendar, not the browser's.
 */
export const DEFAULT_TIME_ZONE = 'Africa/Nairobi';
const MINUTE = 60 * 1000;
const HOUR = 60 * MINUTE;
const DAY = 24 * HOUR;

export function safeTimeZone(timeZone) {
  if (!timeZone) return DEFAULT_TIME_ZONE;
  try {
    new Intl.DateTimeFormat('en-GB', { timeZone });
    return timeZone;
  } catch {
    return DEFAULT_TIME_ZONE;
  }
}

// YYYY-MM-DD for the given instant, as seen in the zone.
const calendarDay = (date, timeZone) => new Intl.DateTimeFormat('en-CA', {
  timeZone, year: 'numeric', month: '2-digit', day: '2-digit',
}).format(date);

const plural = (count, unit) => `${count} ${unit}${count === 1 ? '' : 's'} ago`;

/** "Just now", "5 minutes ago", "2 hours ago", "Yesterday", "3 days ago", or a date. */
export function relativeReactionTime(isoValue, timeZone, now = new Date()) {
  const at = new Date(isoValue);
  if (!isoValue || Number.isNaN(at.getTime())) return '';
  const zone = safeTimeZone(timeZone);
  const elapsed = now.getTime() - at.getTime();
  if (elapsed < MINUTE) return 'Just now'; // also covers small clock differences
  if (elapsed < HOUR) return plural(Math.floor(elapsed / MINUTE), 'minute');
  const today = calendarDay(now, zone);
  const day = calendarDay(at, zone);
  if (day === today) return plural(Math.floor(elapsed / HOUR), 'hour');
  const daysAgo = Math.round((Date.parse(today) - Date.parse(day)) / DAY);
  if (daysAgo === 1) return 'Yesterday';
  if (daysAgo < 7) return `${daysAgo} days ago`;
  const sameYear = day.slice(0, 4) === today.slice(0, 4);
  return new Intl.DateTimeFormat('en-GB', {
    timeZone: zone, day: 'numeric', month: 'short', ...(sameYear ? {} : { year: 'numeric' }),
  }).format(at);
}

/** Full date and time in the company zone, e.g. "Fri, 28 Nov 2026, 14:05 EAT". */
export function exactReactionTime(isoValue, timeZone) {
  const at = new Date(isoValue);
  if (!isoValue || Number.isNaN(at.getTime())) return '';
  return new Intl.DateTimeFormat('en-GB', {
    timeZone: safeTimeZone(timeZone), weekday: 'short', day: 'numeric', month: 'short',
    year: 'numeric', hour: '2-digit', minute: '2-digit', hourCycle: 'h23', timeZoneName: 'short',
  }).format(at);
}
