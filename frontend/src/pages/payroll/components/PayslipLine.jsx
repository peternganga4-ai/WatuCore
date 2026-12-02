import cn from '../../../utils/cn';

/** One label/amount row of a payslip; `strong` marks a subtotal. */
export default function PayslipLine({ label, value, strong }) {
  return (
    <div
      className={cn(
        'flex items-center justify-between gap-3 py-1.5 text-[12.5px]',
        strong && 'border-t border-[#F0EDF8] pt-2 font-semibold',
      )}
    >
      <span className={strong ? 'text-ink' : 'text-ink-muted'}>{label}</span>
      <span className="tabular-nums text-ink">{value}</span>
    </div>
  );
}
