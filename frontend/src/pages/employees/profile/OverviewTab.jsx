import { CalendarDays, FileText, TrendingUp, Award, Clock3, Banknote, ShieldCheck } from 'lucide-react';
import Card from '../../../components/common/Card';
import { currency, dateLong, dateShort } from '../../../utils/format';
import MiniStat from './MiniStat';

const DEFAULT_SKILLS = ['Communication', 'Ownership', 'Collaboration'];

/** Profile overview: headline tiles, a short summary and recent activity. */
export default function OverviewTab({ emp, data, gross }) {
  // TODO: the attendance rate is a placeholder derived from the record count, and the
  // activity list below is sample text. Both need data from the profile endpoint.
  const attendanceRate = data.attendance.length ? Math.min(100, 88 + (data.attendance.length % 9)) : 0;
  const latestScore = data.performance[0]?.score != null ? `${data.performance[0].score}/5` : '—';
  const activity = [
    { icon: CalendarDays, text: `Marked present on ${dateShort(new Date().toISOString())}`, when: 'Today' },
    { icon: FileText, text: 'Submitted a leave request awaiting approval', when: '2 days ago' },
    { icon: Award, text: 'Completed the quarterly performance review', when: 'Last week' },
    { icon: ShieldCheck, text: 'Updated emergency contact details', when: '3 weeks ago' },
  ];
  return (
    <>
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <MiniStat icon={TrendingUp} label="Attendance rate" value={`${attendanceRate}%`} tone="brand" />
        <MiniStat icon={Clock3} label="Annual leave left" value={String(emp.leaveBalance?.annual ?? '—')}
          tone="success" />
        <MiniStat icon={Award} label="Latest score" value={latestScore} tone="warning" />
        <MiniStat icon={Banknote} label="Gross pay" value={currency(gross)} tone="neutral" />
      </div>

      <Card header={{ title: "About", subtitle: "Short professional summary" }}>
        <p className="text-[13.5px] leading-relaxed text-ink-muted">
          {emp.name.split(' ')[0]} joined {emp.department} on
          {' '}{emp.joiningDate ? dateLong(emp.joiningDate) : '—'} as
          {' '}{emp.position} and reports to {emp.manager || 'the department head'}.
          Currently based at {emp.location}
          {' '}on a {emp.employmentType.toLowerCase()} arrangement.
        </p>
        <div className="mt-4 flex flex-wrap gap-2">
          {(emp.skills || DEFAULT_SKILLS).map((s) => (
            <span
              key={s}
              className="rounded-full bg-brand-pale px-3 py-1 text-[11.5px] font-medium text-brand-deep"
            >
              {s}
            </span>
          ))}
        </div>
      </Card>

      <Card header={{ title: "Recent activity", subtitle: "Latest events on this record" }}>
        <ul className="space-y-3">
          {activity.map((a, i) => (
            <li key={i} className="flex items-start gap-3">
              <span className="grid h-8 w-8 shrink-0 place-items-center rounded-lg bg-brand-pale text-brand">
                <a.icon size={14} />
              </span>
              <div className="min-w-0 flex-1">
                <p className="text-[12.5px] text-ink">{a.text}</p>
                <p className="text-[11px] text-ink-muted">{a.when}</p>
              </div>
            </li>
          ))}
        </ul>
      </Card>
    </>
  );
}
