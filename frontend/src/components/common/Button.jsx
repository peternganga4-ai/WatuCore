import cn from '../../utils/cn';
import { Loader2 } from 'lucide-react';

const variants = {
  primary:
    'bg-brand text-white hover:bg-brand-deep shadow-[0_6px_18px_-8px_rgba(91,43,239,.9)] active:translate-y-px',
  secondary: 'bg-brand-pale text-brand-deep hover:bg-brand-light/40 border border-brand-light/50',
  outline: 'bg-white border border-[#DDD8EE] text-ink hover:border-brand/40 hover:text-brand',
  ghost: 'bg-transparent text-ink-muted hover:bg-brand-pale hover:text-brand-deep',
  danger: 'bg-danger text-white hover:bg-red-600',
  success: 'bg-success text-white hover:bg-emerald-700',
  dark: 'bg-brand-deep text-white hover:bg-[#1a1349]',
};

const sizes = {
  sm: 'h-9 px-3 text-[13px] gap-1.5 rounded-lg',
  md: 'h-10 px-4 text-sm gap-2 rounded-xl',
  lg: 'h-12 px-6 text-[15px] gap-2 rounded-xl',
  icon: 'h-10 w-10 justify-center rounded-xl',
};

export default function Button({
  children,
  variant = 'primary',
  size = 'md',
  className,
  icon: Icon,
  iconRight: IconRight,
  loading = false,
  fullWidth = false,
  as: Tag = 'button',
  ...props
}) {
  return (
    <Tag
      className={cn(
        'inline-flex items-center font-semibold transition-all duration-200 ease-soft',
        'disabled:opacity-50 disabled:pointer-events-none select-none whitespace-nowrap',
        variants[variant],
        sizes[size],
        fullWidth && 'w-full justify-center',
        className
      )}
      {...props}
    >
      {loading ? (
        <Loader2 size={16} className="animate-spin" />
      ) : (
        Icon && <Icon size={size === 'sm' ? 15 : 17} strokeWidth={2.2} />
      )}
      {children}
      {IconRight && <IconRight size={size === 'sm' ? 15 : 17} strokeWidth={2.2} />}
    </Tag>
  );
}
