import cn from '../../utils/cn';

export function CardHeader({ title, subtitle, action, className }) {
  return (
    <div className={cn('flex items-start justify-between gap-3 mb-4', className)}>
      <div className="min-w-0">
        <h3 className="text-[15px] font-semibold text-ink leading-tight">{title}</h3>
        {subtitle && <p className="text-[13px] text-ink-muted mt-1">{subtitle}</p>}
      </div>
      {action && <div className="shrink-0">{action}</div>}
    </div>
  );
}

/**
 * Card — the base surface for every panel.
 * Pass `header={{ title, subtitle, action }}` for a standard heading block.
 */
export default function Card({ children, className, padded = true, header, as: Tag = 'div', ...props }) {
  return (
    <Tag className={cn('card', padded && 'p-5', className)} {...props}>
      {header && <CardHeader {...header} />}
      {children}
    </Tag>
  );
}
