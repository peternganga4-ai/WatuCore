import cn from '../../utils/cn';
import { ArrowUpRight, ArrowDownRight, Minus } from 'lucide-react';

const tones = {
  brand: 'bg-brand-pale text-brand',
  success: 'bg-success/10 text-success',
  warning: 'bg-warning/10 text-[#B45309]',
  danger: 'bg-danger/10 text-danger',
  info: 'bg-info/10 text-info',
  dark: 'bg-brand-deep/10 text-brand-deep',
};

/**
 * KPI tile used across every dashboard.
 * `delta` is the percentage/absolute change vs the previous period.
 * `deltaLabel` describes the comparison window so numbers are never context-free.
 */
export default function StatCard({
  label,
  value,
  delta,
  deltaLabel = 'vs last month',
  icon: Icon,
  tone = 'brand',
  suffix,
  hint,
  invertDelta = false,
  className,
}) {
  const hasDelta = delta != null && !Number.isNaN(Number(delta));
  const up = Number(delta) > 0;
  const flat = Number(delta) === 0;
  const good = invertDelta ? !up : up;

  return (
    <div className={cn('card p-5 transition-shadow duration-200 hover:shadow-pop', className)}>
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          <p className="text-[12.5px] font-medium text-ink-muted truncate">{label}</p>
          <p className="mt-2 text-[26px] font-bold leading-none tracking-tight text-ink">
            {value}
            {suffix && <span className="ml-1 text-[15px] font-semibold text-ink-muted">{suffix}</span>}
          </p>
        </div>
        {Icon && (
          <span className={cn('grid h-10 w-10 shrink-0 place-items-center rounded-xl', tones[tone])}>
            <Icon size={18} strokeWidth={2.1} />
          </span>
        )}
      </div>

      <div className="mt-3.5 flex flex-wrap items-center gap-x-2 gap-y-1">
        {hasDelta && (
          <span
            className={cn(
              'inline-flex items-center gap-0.5 rounded-md px-1.5 py-0.5 text-[11.5px] font-semibold',
              flat
                ? 'bg-[#F1EFF8] text-ink-muted'
                : good
                  ? 'bg-success/10 text-success'
                  : 'bg-danger/10 text-danger'
            )}
          >
            {flat ? <Minus size={11} /> : up ? <ArrowUpRight size={11} /> : <ArrowDownRight size={11} />}
            {Math.abs(Number(delta))}%
          </span>
        )}
        {hint ? (
          <span className="text-[11.5px] text-ink-muted">{hint}</span>
        ) : (
          hasDelta && <span className="text-[11.5px] text-ink-muted">{deltaLabel}</span>
        )}
      </div>
    </div>
  );
}
