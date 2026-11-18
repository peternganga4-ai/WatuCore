import cn from '../../utils/cn';

/**
 * Wrapper that gives every chart the same frame, title and optional action row.
 */
export default function ChartCard({
  title,
  subtitle,
  action,
  children,
  className,
  bodyClassName,
  legend,
  footer,
}) {
  return (
    <section className={cn('card p-5 min-w-0', className)}>
      <div className="mb-4 flex items-start justify-between gap-3">
        <div className="min-w-0">
          <h3 className="text-[15px] font-semibold leading-tight text-ink">{title}</h3>
          {subtitle && <p className="mt-1 text-[12.5px] text-ink-muted">{subtitle}</p>}
        </div>
        {action && <div className="shrink-0">{action}</div>}
      </div>

      {legend && <div className="mb-3 flex flex-wrap gap-x-4 gap-y-1.5">{legend}</div>}

      <div className={cn('min-w-0', bodyClassName)}>{children}</div>

      {footer && <div className="mt-4 border-t border-[#F0EDF8] pt-3">{footer}</div>}
    </section>
  );
}

export function LegendItem({ color, label, value }) {
  return (
    <span className="inline-flex items-center gap-1.5 text-[11.5px] font-medium text-ink-muted">
      <span className="h-2 w-2 rounded-full" style={{ background: color }} />
      {label}
      {value != null && <span className="font-semibold text-ink">{value}</span>}
    </span>
  );
}
