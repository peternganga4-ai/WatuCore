// Facts for the employee overview, built only from what the API returned to this caller.
// Nothing is estimated: missing or withheld data is reported as missing.
import { isScored, scoreLabel } from '../../performance/reviewScores.js';

/** The attendance summary from GET /attendance/<id> (present over working days, 45 days). */
export function attendanceStat(summary) {
  if (!summary || !summary.daysExpected) return { value: '—', hint: 'No attendance recorded' };
  return { value: `${summary.rate}%`,
    hint: `${summary.daysPresent} of ${summary.daysExpected} working days, last 45 days` };
}

/** Score of the scored review with the latest due date; reviews arrive oldest first. */
export function latestScore(reviews = []) {
  const scored = reviews.filter(isScored);
  if (!scored.length) return '—';
  const latest = scored.reduce((a, b) => ((b.due || '') >= (a.due || '') ? b : a));
  return scoreLabel(latest.score);
}

/** Basic plus allowances, or null when the API withheld salary from this role. */
export function grossPay(emp) {
  if (emp?.basicSalary == null && emp?.allowances == null) return null;
  return (emp.basicSalary || 0) + (emp.allowances || 0);
}

/** Name and "relationship · phone" from the recorded parts only, or null when none exist. */
export function emergencyContact(contact) {
  const [name, relationship, phone] = ['name', 'relationship', 'phone']
    .map((key) => (typeof contact?.[key] === 'string' ? contact[key].trim() : ''));
  if (!name && !phone) return null;
  return { name: name || 'Name not recorded', detail: [relationship, phone].filter(Boolean).join(' · ') };
}

/**
 * Real dated events from sections this caller may read: attendance days and leave
 * applications/decisions. Reviews carry no completion date, so they are not listed.
 */
export function recentActivity({ attendance = [], leave = [] }, allowed = {}, limit = 5) {
  const events = [];
  if (allowed.attendance !== false) {
    for (const r of attendance) {
      if (r.date) events.push({ kind: 'attendance', date: r.date, text: `Attendance: ${r.status}` });
    }
  }
  if (allowed.leave !== false) {
    for (const r of leave) {
      const type = r.type ? `${r.type} leave` : 'Leave';
      if (r.appliedOn) events.push({ kind: 'leave', date: r.appliedOn, text: `Applied for ${type.toLowerCase()}` });
      if (r.decidedOn && r.status && r.status !== 'Pending') {
        events.push({ kind: 'leave', date: r.decidedOn, text: `${type} ${r.status.toLowerCase()}` });
      }
    }
  }
  return events.sort((a, b) => (a.date < b.date ? 1 : a.date > b.date ? -1 : 0)).slice(0, limit);
}
