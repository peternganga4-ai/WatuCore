import cn from '../../../utils/cn';

/** One compensation figure; `highlight` marks the gross total. */
export default function PayTile({ label, value, highlight }) {
  const frame = highlight ? 'bg-brand-pale ring-brand/20' : 'bg-[#FBFAFE] ring-[#ECE9F6]';
  return (
    <div className={cn('rounded-xl p-3.5 ring-1 ring-inset', frame)}>
      <p className="text-[11px] uppercase tracking-wide text-ink-muted">{label}</p>
      <p className={cn('mt-1 text-[15px] font-bold', highlight ? 'text-brand-deep' : 'text-ink')}>{value}</p>
    </div>
  );
}
