import { useState } from 'react';
import cn from '../../utils/cn';

export default function Tooltip({ label, children, side = 'top', className }) {
  const [show, setShow] = useState(false);
  const pos = {
    top: 'bottom-full left-1/2 -translate-x-1/2 mb-2',
    bottom: 'top-full left-1/2 -translate-x-1/2 mt-2',
    right: 'left-full top-1/2 -translate-y-1/2 ml-2',
  }[side];
  return (
    <span
      className={cn('relative inline-flex', className)}
      onMouseEnter={() => setShow(true)}
      onMouseLeave={() => setShow(false)}
      onFocus={() => setShow(true)}
      onBlur={() => setShow(false)}
    >
      {children}
      {show && (
        <span
          role="tooltip"
          className={cn(
            'pointer-events-none absolute z-50 whitespace-nowrap rounded-lg bg-brand-deep px-2.5 py-1.5 text-[11.5px] font-medium text-white shadow-lg animate-fade-in',
            pos
          )}
        >
          {label}
        </span>
      )}
    </span>
  );
}
