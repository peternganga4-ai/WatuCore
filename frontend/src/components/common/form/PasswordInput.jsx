import { forwardRef, useState, useId } from 'react';
import { Eye, EyeOff } from 'lucide-react';
import cn from '../../../utils/cn';
import FieldLabel from './FieldLabel';

/** Password field with a show/hide toggle. */
export const PasswordInput = forwardRef(function PasswordInput(
  { label, error, id, required, ...props },
  ref
) {
  const [show, setShow] = useState(false);
  const autoId = useId();
  const inputId = id || autoId;
  return (
    <div>
      <FieldLabel htmlFor={inputId} label={label} required={required} />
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
          aria-controls={inputId}
        >
          {show ? <EyeOff size={17} /> : <Eye size={17} />}
        </button>
      </div>
      {error ? <p className="hint">{error}</p> : null}
    </div>
  );
});
