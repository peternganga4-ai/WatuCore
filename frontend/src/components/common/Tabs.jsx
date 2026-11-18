import cn from '../../utils/cn';

export default function Tabs({ tabs, active, onChange, variant = 'underline', className }) {
  if (variant === 'pill') {
    return (
      <div className={cn('inline-flex flex-wrap gap-1 rounded-xl bg-[#F2F0FA] p-1', className)} role="tablist">
        {tabs.map((t) => (
          <button
            key={t.value}
            role="tab"
            aria-selected={active === t.value}
            onClick={() => onChange(t.value)}
            className={cn(
              'rounded-lg px-3.5 py-1.5 text-[13px] font-semibold transition',
              active === t.value ? 'bg-white text-brand-deep shadow-sm' : 'text-ink-muted hover:text-ink'
            )}
          >
            {t.label}
            {t.count != null && <span className="ml-1.5 text-[11px] opacity-70">{t.count}</span>}
          </button>
        ))}
      </div>
    );
  }
  return (
    <div className={cn('flex gap-1 overflow-x-auto border-b border-[#ECE9F6]', className)} role="tablist">
      {tabs.map((t) => (
        <button
          key={t.value}
          role="tab"
          aria-selected={active === t.value}
          onClick={() => onChange(t.value)}
          className={cn(
            'relative whitespace-nowrap px-3.5 py-3 text-[13.5px] font-semibold transition',
            active === t.value ? 'text-brand-deep' : 'text-ink-muted hover:text-ink'
          )}
        >
          {t.label}
          {active === t.value && (
            <span className="absolute inset-x-2 -bottom-px h-0.5 rounded-full bg-brand" />
          )}
        </button>
      ))}
    </div>
  );
}
