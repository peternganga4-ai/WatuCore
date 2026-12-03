import { forwardRef } from 'react';

export const Checkbox = forwardRef(function Checkbox({ label, error, className, ...props }, ref) {
  return (
    <div className={className}>
      <label className="inline-flex items-start gap-2.5 text-[13px] text-ink cursor-pointer select-none">
        <input
          ref={ref}
          type="checkbox"
          className={'mt-0.5 h-4 w-4 rounded border-[#CFC9E6] text-brand focus:ring-brand/30 accent-brand '
            + 'cursor-pointer'}
          {...props}
        />
        <span className="leading-snug">{label}</span>
      </label>
      {error && <p className="hint">{error}</p>}
    </div>
  );
});
