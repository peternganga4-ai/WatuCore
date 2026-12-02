import { forwardRef, useId } from 'react';
import cn from '../../../utils/cn';
import FieldLabel from './FieldLabel';

function baseClass(error) {
  return cn('field', error && 'field-error');
}

/** Text input with label, error or hint, and an optional leading icon. */
export const Input = forwardRef(function Input(
  { label, error, hint, icon: Icon, className, containerClass, id, required, ...props },
  ref
) {
  const autoId = useId();
  const inputId = id || autoId;
  return (
    <div className={containerClass}>
      <FieldLabel htmlFor={inputId} label={label} required={required} />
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
      {error ? <p className="hint">{error}</p>
        : hint ? <p className="mt-1 text-xs text-ink-muted">{hint}</p> : null}
    </div>
  );
});
