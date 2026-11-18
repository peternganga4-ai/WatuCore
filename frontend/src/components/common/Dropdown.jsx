import { cloneElement, isValidElement, useEffect, useRef, useState } from 'react';
import cn from '../../utils/cn';

export default function Dropdown({ trigger, items = [], align = 'right', width = 'w-52' }) {
  const [open, setOpen] = useState(false);
  const ref = useRef(null);
  const toggle = () => setOpen((o) => !o);
  const onTriggerKeyDown = (event) => {
    if (event.key === 'Enter' || event.key === ' ') {
      event.preventDefault();
      toggle();
    }
  };
  const triggerElement = isValidElement(trigger)
    ? cloneElement(trigger, {
      onClick: (event) => { trigger.props.onClick?.(event); toggle(); },
      onKeyDown: (event) => {
        trigger.props.onKeyDown?.(event);
        if (trigger.type !== 'button') onTriggerKeyDown(event);
      },
      'aria-haspopup': 'menu',
      'aria-expanded': open,
      ...(trigger.type === 'button' ? {} : { role: 'button', tabIndex: trigger.props.tabIndex ?? 0 }),
    })
    : <button type="button" onClick={toggle} aria-haspopup="menu" aria-expanded={open}>{trigger}</button>;

  useEffect(() => {
    if (!open) return;
    const onClick = (e) => !ref.current?.contains(e.target) && setOpen(false);
    const onKey = (e) => e.key === 'Escape' && setOpen(false);
    document.addEventListener('mousedown', onClick);
    document.addEventListener('keydown', onKey);
    return () => {
      document.removeEventListener('mousedown', onClick);
      document.removeEventListener('keydown', onKey);
    };
  }, [open]);

  return (
    <div className="relative inline-block" ref={ref}>
      {triggerElement}
      {open && (
        <div
          role="menu"
          className={cn(
            'absolute z-40 mt-2 rounded-xl border border-[#ECE9F6] bg-white shadow-pop py-1.5 animate-scale-in origin-top',
            width,
            align === 'right' ? 'right-0' : 'left-0'
          )}
        >
          {items.map((item, i) =>
            item.divider ? (
              <div key={`d-${i}`} className="my-1.5 h-px bg-[#F0EDF8]" />
            ) : (
              <button
                key={item.label}
                type="button"
                role="menuitem"
                onClick={() => {
                  setOpen(false);
                  item.onClick?.();
                }}
                disabled={item.disabled}
                className={cn(
                  'w-full flex items-center gap-2.5 px-3.5 py-2 text-[13px] font-medium text-left transition',
                  item.danger ? 'text-danger hover:bg-danger/5' : 'text-ink hover:bg-brand-pale',
                  'disabled:opacity-40 disabled:pointer-events-none'
                )}
              >
                {item.icon && <item.icon size={15} className="shrink-0" />}
                {item.label}
              </button>
            )
          )}
        </div>
      )}
    </div>
  );
}
