import { LogIn, LogOut, CalendarDays } from 'lucide-react';
import Card from '../../../components/common/Card';
import Button from '../../../components/common/Button';

const todayLabel = () => new Date().toLocaleDateString('en-GB', {
  weekday: 'long', day: 'numeric', month: 'long',
});

/** The violet "Today" card with the clock in / clock out button. */
export default function ClockCard({ clock }) {
  const { clockedIn, clockInTime } = clock;
  return (
    <Card
      className={'flex flex-col justify-between bg-gradient-to-br from-brand-deep to-[#3A1FA8] '
        + 'text-white ring-0'}
    >
      <div>
        <div className="flex items-center justify-between">
          <p className="text-[12px] font-semibold uppercase tracking-wider text-white/60">Today</p>
          <CalendarDays size={16} className="text-white/60" />
        </div>
        <p className="mt-1 text-[26px] font-bold leading-tight">{todayLabel()}</p>
        <p className="text-[12.5px] text-white/70">
          {clockedIn
            ? `Clocked in at ${clockInTime?.toTimeString().slice(0, 5)}`
            : 'You have not clocked in yet'}
        </p>
        <div className="mt-4 rounded-xl bg-white/10 p-3">
          <p className="text-[11px] uppercase tracking-wide text-white/60">Worked today</p>
          <p className="text-[22px] font-bold tabular-nums">{clockedIn ? clock.clockElapsed : '—'}</p>
        </div>
      </div>
      <div className="mt-4 space-y-2">
        <Button
          fullWidth
          variant={clockedIn ? 'danger' : 'primary'}
          className={clockedIn ? '' : '!bg-white !text-brand-deep hover:!bg-white/90'}
          icon={clockedIn ? LogOut : LogIn}
          loading={clock.pending}
          onClick={clock.handleClock}
        >
          {clockedIn ? 'Clock out' : 'Clock in now'}
        </Button>
      </div>
    </Card>
  );
}
