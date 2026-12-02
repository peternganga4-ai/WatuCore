import cn from '../../../utils/cn';

const WEEKDAYS = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
const STYLES = {
  present: 'bg-success/12 text-success ring-success/20',
  late: 'bg-warning/15 text-[#B45309] ring-warning/25',
  leave: 'bg-info/10 text-info ring-info/20',
  weekend: 'bg-[#F7F6FB] text-ink-muted/50 ring-transparent',
  empty: 'bg-white text-ink-muted/60 ring-[#F1EFF8]',
};
const CELL = 'relative grid aspect-square place-items-center rounded-lg text-[12.5px] font-semibold '
  + 'ring-1 ring-inset transition hover:scale-[1.04]';

// A late day shows as late even though the person was present.
const dayState = (day) => (day.late ? 'late' : day.present ? 'present' : day.onLeave ? 'leave'
  : day.isWeekend ? 'weekend' : 'empty');

const Legend = ({ swatch, children }) => (
  <span className="flex items-center gap-1.5">
    <span className={`h-2.5 w-2.5 rounded-sm ${swatch}`} /> {children}
  </span>
);

/** Month grid of recorded attendance counts. */
export default function AttendanceCalendar({ data }) {
  const first = new Date(data.year, data.month - 1, 1);
  const firstDay = first.getDay();
  const days = data.days || [];
  const counts = days.reduce((acc, day) => {
    acc.present += day.present || 0;
    acc.late += day.late || 0;
    acc.leave += day.onLeave || 0;
    return acc;
  }, { present: 0, late: 0, leave: 0 });
  return (
    <div className="p-5">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <div>
          <h4 className="text-[14px] font-semibold text-ink">
            {data.label}
          </h4>
          <p className="text-[12px] text-ink-muted">Your personal attendance for the month</p>
        </div>
        <div className="flex flex-wrap gap-3 text-[11.5px] text-ink-muted">
          <Legend swatch="bg-success/50">{counts.present} present</Legend>
          <Legend swatch="bg-warning/60">{counts.late} late</Legend>
          <Legend swatch="bg-info/40">{counts.leave} leave</Legend>
        </div>
      </div>

      <div className="grid grid-cols-7 gap-1.5 text-center">
        {WEEKDAYS.map((d) => (
          <div key={d} className="pb-1 text-[11px] font-semibold uppercase tracking-wide text-ink-muted">
            {d}
          </div>
        ))}
        {Array.from({ length: firstDay }).map((_, i) => <div key={`pad-${i}`} />)}
        {days.map((day) => (
          <div
            key={day.date}
            title={`${day.date}: ${day.present} present, ${day.late} late, `
              + `${day.absent} absent, ${day.onLeave} on leave`}
            className={cn(CELL, STYLES[dayState(day)])}
          >
            {day.day}
          </div>
        ))}
      </div>
      <p className="mt-4 text-[11.5px] text-ink-muted">
        Calendar counts come from recorded attendance for the selected month.
      </p>
    </div>
  );
}
