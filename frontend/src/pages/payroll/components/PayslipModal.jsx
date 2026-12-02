import { Printer } from 'lucide-react';
import Button from '../../../components/common/Button';
import Modal from '../../../components/common/Modal';
import { currency } from '../../../utils/format';
import PayslipLine from './PayslipLine';
import PayslipSummary from './PayslipSummary';

const ColumnHeading = ({ children }) => (
  <p className="mb-2 text-[11px] font-semibold uppercase tracking-wide text-ink-muted">{children}</p>
);

/** A payslip opened from the register by payroll staff. */
export default function PayslipModal({ viewer }) {
  const { payslip } = viewer;
  return (
    <Modal
      open={!!payslip}
      onClose={viewer.close}
      title="Payslip"
      subtitle={payslip ? `${payslip.employeeName} · ${payslip.period}` : ''}
      size="md"
      footer={
        <>
          <Button variant="outline" onClick={viewer.close}>Close</Button>
          <Button icon={Printer} onClick={viewer.printPayslip}>Print / save PDF</Button>
        </>
      }
    >
      {payslip && (
        <div>
          <PayslipSummary payslip={payslip} />
          <div className="mt-4 grid gap-4 sm:grid-cols-2">
            <div>
              <ColumnHeading>Earnings</ColumnHeading>
              <PayslipLine label="Basic salary" value={currency(payslip.basic)} />
              <PayslipLine label="Allowances" value={currency(payslip.allowances)} />
              <PayslipLine label="Gross" value={currency(payslip.gross)} strong />
            </div>
            <div>
              <ColumnHeading>Deductions</ColumnHeading>
              <PayslipLine label="PAYE" value={currency(payslip.paye)} />
              <PayslipLine label="NSSF" value={currency(payslip.nssf)} />
              <PayslipLine label="SHA" value={currency(payslip.sha)} />
              <PayslipLine label="Housing Levy" value={currency(payslip.ahl)} />
              <PayslipLine label="Other" value={currency(payslip.other)} />
              <PayslipLine label="Total deductions" value={currency(payslip.deductions)} strong />
            </div>
          </div>
          {payslip.illustrative && (
            <p className={'mt-4 rounded-lg bg-warning/[0.07] px-3 py-2 text-[11px] '
              + 'leading-relaxed text-[#8A5A05]'}>
              Demo payslip. Statutory deductions come from demo tables, not a legally
              accurate computation. This payroll cannot be approved or paid.
            </p>
          )}
        </div>
      )}
    </Modal>
  );
}
