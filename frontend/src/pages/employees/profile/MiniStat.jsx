import cn from '../../../utils/cn';

const TONES = {
  brand: 'bg-brand-pale text-brand',
  success: 'bg-success/10 text-success',
  warning: 'bg-warning/10 text-[#B45309]',
  neutral: 'bg-[#F1EFF8] text-ink-muted',
};

/** A small icon + value tile on the profile overview. */
export default function MiniStat({ icon: Icon, label, value, tone, hint }) {
  return (
    <div className="card p-4">
      <div className={cn('grid h-8 w-8 place-items-center rounded-lg', TONES[tone])}><Icon size={15} /></div>
      <p className="mt-2.5 text-[17px] font-bold leading-tight text-ink">{value}</p>
      <p className="text-[11.5px] text-ink-muted">{label}</p>
      {hint && <p className="mt-0.5 text-[11px] text-ink-muted">{hint}</p>}
    </div>
  );
}
