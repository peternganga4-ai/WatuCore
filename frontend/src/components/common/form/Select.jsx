import { forwardRef } from 'react';
import cn from '../../../utils/cn';
import FieldLabel from './FieldLabel';

/** Native select. `options` may be strings or {value, label}; `children` are appended. */
export const Select = forwardRef(function Select(
  { label, error, options = [], placeholder, className, children, required, ...props },
  ref
) {
  return (
    <div>
      <FieldLabel label={label} required={required} />
      <div className="relative">
        <select
          ref={ref}
          className={cn('field appearance-none pr-10 cursor-pointer', error && 'field-error', className)}
          {...props}
        >
          {placeholder && <option value="">{placeholder}</option>}
          {options.map((opt) => {
            const value = typeof opt === 'string' ? opt : opt.value;
            const text = typeof opt === 'string' ? opt : opt.label;
            return (
              <option key={value} value={value}>
                {text}
              </option>
            );
          })}
          {children}
        </select>
        <svg
          className="pointer-events-none absolute right-3.5 top-1/2 -translate-y-1/2 text-[#A5A2BC]"
          width="14"
          height="14"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          strokeWidth="2.5"
          strokeLinecap="round"
        >
          <path d="m6 9 6 6 6-6" />
        </svg>
      </div>
      {error && <p className="hint">{error}</p>}
    </div>
  );
});
