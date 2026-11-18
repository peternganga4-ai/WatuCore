import cn from '../../utils/cn';
import { initials } from '../../utils/format';

const palettes = [
  'bg-brand-pale text-brand-deep',
  'bg-[#E7F4EE] text-[#0F7A50]',
  'bg-[#FFF3E0] text-[#B45309]',
  'bg-[#E8F0FE] text-[#1A56C4]',
  'bg-[#FDE9F1] text-[#B3245F]',
  'bg-[#F0ECFF] text-[#4B21C9]',
];

const sizes = {
  xs: 'h-7 w-7 text-[10px]',
  sm: 'h-9 w-9 text-[11px]',
  md: 'h-11 w-11 text-sm',
  lg: 'h-14 w-14 text-base',
  xl: 'h-24 w-24 text-2xl',
};

export default function Avatar({ name = '', src, size = 'sm', ring = false, className, status }) {
  const idx = name.split('').reduce((a, c) => a + c.charCodeAt(0), 0) % palettes.length;
  return (
    <span className={cn('relative inline-flex shrink-0', className)}>
      {src ? (
        <img
          src={src}
          alt={name}
          className={cn('rounded-full object-cover', sizes[size], ring && 'ring-2 ring-white')}
        />
      ) : (
        <span
          className={cn(
            'inline-flex items-center justify-center rounded-full font-bold',
            palettes[idx],
            sizes[size],
            ring && 'ring-2 ring-white'
          )}
        >
          {initials(name) || '—'}
        </span>
      )}
      {status && (
        <span
          className={cn(
            'absolute -bottom-0.5 -right-0.5 h-2.5 w-2.5 rounded-full border-2 border-white',
            status === 'online' ? 'bg-success' : 'bg-[#B4B1C9]'
          )}
        />
      )}
    </span>
  );
}
