import cn from '../../utils/cn';

const tones = {
  success: 'bg-success/10 text-success ring-success/20',
  warning: 'bg-warning/10 text-[#B45309] ring-warning/20',
  danger: 'bg-danger/10 text-danger ring-danger/20',
  info: 'bg-info/10 text-info ring-info/20',
  brand: 'bg-brand-pale text-brand-deep ring-brand-light/40',
  neutral: 'bg-[#F1EFF8] text-ink-muted ring-[#E4E0F0]',
  dark: 'bg-brand-deep/10 text-brand-deep ring-brand-deep/15',
};

export function Dot({ tone = 'success' }) {
  const colors = { success: 'bg-success', warning: 'bg-warning', danger: 'bg-danger', info: 'bg-info', neutral: 'bg-[#B4B1C9]', brand: 'bg-brand' };
  return <span className={cn('inline-block h-1.5 w-1.5 rounded-full', colors[tone])} />;
}

export default function Badge({ children, tone = 'neutral', className, dot = false }) {
  return (
    <span
      className={cn(
        'inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-[11.5px] font-semibold',
        'ring-1 ring-inset whitespace-nowrap',
        tones[tone],
        className
      )}
    >
      {dot && <Dot tone={tone} />}
      {children}
    </span>
  );
}

const STATUS_TONES = {
  Active: 'success',
  Present: 'success',
  Approved: 'success',
  Hired: 'success',
  Paid: 'success',
  Completed: 'success',
  'On Time': 'success',
  Probation: 'warning',
  Pending: 'warning',
  Due: 'warning',
  Late: 'warning',
  'On Leave': 'info',
  Shortlisted: 'info',
  Reviewed: 'info',
  Scheduled: 'info',
  Interviewed: 'brand',
  Offered: 'brand',
  Absent: 'danger',
  Rejected: 'danger',
  Deactivated: 'neutral',
  Suspended: 'danger',
  Draft: 'neutral',
  Closed: 'neutral',
  Open: 'success',
};

export function StatusBadge({ status }) {
  return <Badge tone={STATUS_TONES[status] || 'neutral'} dot>{status}</Badge>;
}
