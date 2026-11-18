import cn from '../../utils/cn';

const tones = { brand: 'bg-brand', success: 'bg-success', warning: 'bg-warning', danger: 'bg-danger', info: 'bg-info' };

export default function ProgressBar({ value = 0, tone = 'brand', className, height = 'h-2' }) {
  const v = Math.min(100, Math.max(0, Number(value) || 0));
  return (
    <div className={cn('w-full rounded-full bg-[#F0EDF8] overflow-hidden', height, className)} role="progressbar" aria-valuenow={v} aria-valuemin={0} aria-valuemax={100}>
      <div className={cn('h-full rounded-full transition-all duration-500', tones[tone])} style={{ width: `${v}%` }} />
    </div>
  );
}
