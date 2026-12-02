import { Link } from 'react-router-dom';
import {
  CalendarCheck, CalendarOff, Wallet, UserPlus, ArrowRight, Clock, TrendingUp, Briefcase,
} from 'lucide-react';
import Button from '../../../components/common/Button';
import Badge from '../../../components/common/Badge';
import { relative, dateShort } from '../../../utils/format';

const ACTIVITY_ICONS = {
  leave: { icon: CalendarOff, tone: 'bg-warning/10 text-[#B45309]' },
  employee: { icon: UserPlus, tone: 'bg-brand-pale text-brand' },
  payroll: { icon: Wallet, tone: 'bg-success/10 text-success' },
  performance: { icon: TrendingUp, tone: 'bg-info/10 text-info' },
  recruitment: { icon: Briefcase, tone: 'bg-brand-deep/10 text-brand-deep' },
  attendance: { icon: CalendarCheck, tone: 'bg-brand-pale text-brand-deep' },
};
const EVENT_ICON = 'grid h-9 w-9 shrink-0 place-items-center rounded-lg bg-[#FBFAFE] text-ink-muted '
  + 'ring-1 ring-inset ring-[#ECE9F6]';

/** Audit-trail activity (admin and HR only) beside upcoming deadlines. */
export default function ActivityAndEvents({ activity, events }) {
  return (
    <div className="mt-5 grid gap-5 lg:grid-cols-3">
      <section className="card lg:col-span-2">
        <div className="flex items-center justify-between gap-3 border-b border-[#F0EDF8] px-5 py-4">
          <div>
            <h3 className="text-[15px] font-semibold text-ink">Recent activities</h3>
            <p className="mt-0.5 text-[12.5px] text-ink-muted">Latest changes recorded in the workspace</p>
          </div>
          <Button variant="ghost" size="sm" as={Link} to="/app/notifications" iconRight={ArrowRight}>
            All activity
          </Button>
        </div>
        <ul className="divide-y divide-[#F5F3FB]">
          {activity.map((a) => {
            const meta = ACTIVITY_ICONS[a.type] || ACTIVITY_ICONS.employee;
            return (
              <li key={a.id} className="flex items-start gap-3 px-5 py-3.5">
                <span className={`mt-0.5 grid h-8 w-8 shrink-0 place-items-center rounded-lg ${meta.tone}`}>
                  <meta.icon size={15} />
                </span>
                <div className="min-w-0 flex-1">
                  <p className="text-[13px] font-semibold leading-snug text-ink">{a.title}</p>
                  <p className="text-[12.5px] leading-snug text-ink-muted">{a.detail}</p>
                </div>
                <div className="shrink-0 text-right">
                  <p className="text-[11.5px] text-ink-muted">{relative(a.time)}</p>
                  <p className="text-[11px] text-[#A5A2BC]">{a.actor}</p>
                </div>
              </li>
            );
          })}
        </ul>
      </section>

      <section className="card">
        <div className="border-b border-[#F0EDF8] px-5 py-4">
          <h3 className="text-[15px] font-semibold text-ink">Upcoming events</h3>
          <p className="mt-0.5 text-[12.5px] text-ink-muted">Deadlines and runs ahead</p>
        </div>
        <ul className="divide-y divide-[#F5F3FB]">
          {events.map((e) => (
            <li key={e.id} className="flex items-start gap-3 px-5 py-3.5">
              <span className={EVENT_ICON}>
                <Clock size={15} />
              </span>
              <div className="min-w-0 flex-1">
                <p className="text-[12.5px] font-semibold leading-snug text-ink">{e.title}</p>
                <p className="mt-0.5 text-[11.5px] text-ink-muted">{dateShort(e.date)}</p>
              </div>
              <Badge tone={e.tone}>{e.type}</Badge>
            </li>
          ))}
        </ul>
        <div className="border-t border-[#F0EDF8] p-4">
          <Button variant="outline" size="sm" fullWidth as={Link} to="/app/recruitment"
            iconRight={ArrowRight}>
            Open recruitment pipeline
          </Button>
        </div>
      </section>
    </div>
  );
}
