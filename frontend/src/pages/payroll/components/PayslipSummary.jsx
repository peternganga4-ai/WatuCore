import { currency } from '../../../utils/format';

/** The violet net/gross banner at the top of a payslip. */
export default function PayslipSummary({ payslip }) {
  return (
    <div className="flex items-center justify-between rounded-xl bg-brand-pale px-4 py-3">
      <div>
        <p className="text-[11px] uppercase tracking-wide text-brand-deep/70">Net pay</p>
        <p className="text-[22px] font-bold text-brand-deep">{currency(payslip.net)}</p>
      </div>
      <div className="text-right">
        <p className="text-[11px] uppercase tracking-wide text-brand-deep/70">Gross</p>
        <p className="text-[15px] font-semibold text-brand-deep">{currency(payslip.gross)}</p>
      </div>
    </div>
  );
}
