import { forwardRef, useState, useId } from 'react';
import { Eye, EyeOff } from 'lucide-react';
import cn from '../../utils/cn';

function baseClass(error) {
  return cn('field', error && 'field-error');
}

export const Input = forwardRef(function Input(
  { label, error, hint, icon: Icon, className, containerClass, id, required, ...props },
  ref
) {
  const autoId = useId();
  const inputId = id || autoId;
  return (
    <div className={containerClass}>
      {label && (
        <label htmlFor={inputId} className="label">
          {label} {required && <span className="text-danger">*</span>}
        </label>
      )}
      <div className="relative">
        {Icon && (
          <Icon size={17} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-[#A5A2BC]" />
        )}
        <input
          ref={ref}
          id={inputId}
          className={cn(baseClass(error), Icon && 'pl-10', className)}
          aria-invalid={!!error}
          {...props}
        />
      </div>
      {error ? <p className="hint">{error}</p> : hint ? <p className="mt-1 text-xs text-ink-muted">{hint}</p> : null}
    </div>
  );
});

export const PasswordInput = forwardRef(function PasswordInput({ label, error, id, required, ...props }, ref) {
  const [show, setShow] = useState(false);
  const autoId = useId();
  const inputId = id || autoId;
  return (
    <div>
      {label && (
        <label htmlFor={inputId} className="label">
          {label} {required && <span className="text-danger">*</span>}
        </label>
      )}
      <div className="relative">
        <input
          ref={ref}
          id={inputId}
          type={show ? 'text' : 'password'}
          className={cn('field pr-11', error && 'field-error')}
          aria-invalid={!!error}
          {...props}
        />
        <button
          type="button"
          onClick={() => setShow((s) => !s)}
          className="absolute right-3 top-1/2 -translate-y-1/2 text-[#A5A2BC] hover:text-brand transition"
          aria-label={show ? 'Hide password' : 'Show password'}
        >
          {show ? <EyeOff size={17} /> : <Eye size={17} />}
        </button>
      </div>
      {error ? <p className="hint">{error}</p> : null}
    </div>
  );
});

export const Select = forwardRef(function Select(
  { label, error, options = [], placeholder, className, children, required, ...props },
  ref
) {
  return (
    <div>
      {label && (
        <label className="label">
          {label} {required && <span className="text-danger">*</span>}
        </label>
      )}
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

export const Textarea = forwardRef(function Textarea({ label, error, rows = 4, className, required, ...props }, ref) {
  return (
    <div>
      {label && (
        <label className="label">
          {label} {required && <span className="text-danger">*</span>}
        </label>
      )}
      <textarea
        ref={ref}
        rows={rows}
        className={cn('field resize-y', error && 'field-error', className)}
        {...props}
      />
      {error && <p className="hint">{error}</p>}
    </div>
  );
});

export function Checkbox({ label, error, className, ...props }) {
  return (
    <div className={className}>
      <label className="inline-flex items-start gap-2.5 text-[13px] text-ink cursor-pointer select-none">
        <input
          type="checkbox"
          className="mt-0.5 h-4 w-4 rounded border-[#CFC9E6] text-brand focus:ring-brand/30 accent-brand cursor-pointer"
          {...props}
        />
        <span className="leading-snug">{label}</span>
      </label>
      {error && <p className="hint">{error}</p>}
    </div>
  );
}

export function Switch({ checked, onChange, label, description, disabled }) {
  return (
    <label className={cn('flex items-start justify-between gap-4 cursor-pointer', disabled && 'opacity-60')}>
      <span>
        {label && <span className="block text-sm font-medium text-ink">{label}</span>}
        {description && <span className="block text-[13px] text-ink-muted mt-0.5">{description}</span>}
      </span>
      <button
        type="button"
        role="switch"
        aria-checked={checked}
        disabled={disabled}
        onClick={() => onChange(!checked)}
        className={cn(
          'relative h-6 w-11 shrink-0 rounded-full transition-colors duration-200',
          checked ? 'bg-brand' : 'bg-[#D8D4E8]'
        )}
      >
        <span
          className={cn(
            'absolute top-0.5 h-5 w-5 rounded-full bg-white shadow transition-all duration-200',
            checked ? 'left-[22px]' : 'left-0.5'
          )}
        />
      </button>
    </label>
  );
}

export function FieldGroup({ children, className }) {
  return <div className={cn('grid gap-4 sm:grid-cols-2', className)}>{children}</div>;
}
