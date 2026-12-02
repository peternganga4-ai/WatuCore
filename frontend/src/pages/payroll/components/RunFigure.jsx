import cn from '../../../utils/cn';

/** A labelled amount on a payroll run card. */
export default function RunFigure({ label, value, strong }) {
  return (
    <div className="min-w-0">
      <p className="text-[10.5px] uppercase tracking-wide text-ink-muted">{label}</p>
      <p
        className={cn(
          'truncate text-[12.5px] tabular-nums',
          strong ? 'font-bold text-ink' : 'font-medium text-ink',
        )}
      >
        {value}
      </p>
    </div>
  );
}
