import { forwardRef } from 'react';
import cn from '../../../utils/cn';
import FieldLabel from './FieldLabel';

export const Textarea = forwardRef(function Textarea(
  { label, error, rows = 4, className, required, ...props },
  ref
) {
  return (
    <div>
      <FieldLabel label={label} required={required} />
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
