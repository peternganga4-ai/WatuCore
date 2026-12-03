import { CalendarDays, FileText, TrendingUp, Award, Clock3, Banknote } from 'lucide-react';
import Card from '../../../components/common/Card';
import { currency, dateLong, dateShort } from '../../../utils/format';
import MiniStat from './MiniStat';
import { attendanceStat, latestScore, recentActivity } from './overviewFacts';

const ACTIVITY_ICONS = { attendance: CalendarDays, leave: FileText };

/** Profile overview: headline tiles, a short summary and recent activity, all from the API. */
export default function OverviewTab({ emp, data, gross }) {
  const allowed = data.allowed || {};
  const attendance = attendanceStat(data.attendanceSummary);
  const activity = recentActivity(data, allowed);
  const skills = emp.skills || [];
  return (
    <>
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {allowed.attendance !== false && (
          <MiniStat icon={TrendingUp} label="Attendance rate" value={attendance.value}
            hint={attendance.hint} tone="brand" />
        )}
        <MiniStat icon={Clock3} label="Annual leave left" value={String(emp.leaveBalance?.annual ?? '—')}
          tone="success" />
        {allowed.performance !== false && (
          <MiniStat icon={Award} label="Latest score" value={latestScore(data.performance)} tone="warning" />
        )}
        {gross != null && <MiniStat icon={Banknote} label="Gross pay" value={currency(gross)} tone="neutral" />}
      </div>

      <Card header={{ title: "About", subtitle: "Short professional summary" }}>
        <p className="text-[13.5px] leading-relaxed text-ink-muted">
          {emp.name.split(' ')[0]} joined {emp.department} on
          {' '}{emp.joiningDate ? dateLong(emp.joiningDate) : '—'} as
          {' '}{emp.position} and reports to {emp.manager || 'the department head'}.
          Currently based at {emp.location}
          {emp.employmentType ? ` on a ${emp.employmentType.toLowerCase()} arrangement` : ''}.
        </p>
        <div className="mt-4 flex flex-wrap gap-2">
          {skills.length ? skills.map((s) => (
            <span
              key={s}
              className="rounded-full bg-brand-pale px-3 py-1 text-[11.5px] font-medium text-brand-deep"
            >
              {s}
            </span>
          )) : <span className="text-[12px] text-ink-muted">No skills recorded</span>}
        </div>
      </Card>

      <Card header={{ title: "Recent activity", subtitle: "Latest events on this record" }}>
        {activity.length ? (
          <ul className="space-y-3">
            {activity.map((a, i) => {
              const Icon = ACTIVITY_ICONS[a.kind] || FileText;
              return (
                <li key={`${a.kind}-${a.date}-${i}`} className="flex items-start gap-3">
                  <span className="grid h-8 w-8 shrink-0 place-items-center rounded-lg bg-brand-pale text-brand">
                    <Icon size={14} />
                  </span>
                  <div className="min-w-0 flex-1">
                    <p className="text-[12.5px] text-ink">{a.text}</p>
                    <p className="text-[11px] text-ink-muted">{dateShort(a.date)}</p>
                  </div>
                </li>
              );
            })}
          </ul>
        ) : <p className="text-[12.5px] text-ink-muted">No recent activity</p>}
      </Card>
    </>
  );
}
