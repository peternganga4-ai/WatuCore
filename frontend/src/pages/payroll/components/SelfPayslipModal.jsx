import { Printer } from 'lucide-react';
import Button from '../../../components/common/Button';
import Modal from '../../../components/common/Modal';
import { currency } from '../../../utils/format';
import PayslipLine from './PayslipLine';
import PayslipSummary from './PayslipSummary';

/** The signed-in employee's own payslip (server-approved runs only). */
export default function SelfPayslipModal({ viewer }) {
  const { payslip } = viewer;
  const footer = (
    <>
      <Button variant="outline" onClick={viewer.close}>Close</Button>
      <Button icon={Printer} onClick={viewer.printPayslip}>Print / save PDF</Button>
    </>
  );
  return (
    <Modal open={!!payslip} onClose={viewer.close} title="Payslip"
      subtitle={payslip?.period || ''} size="md" footer={footer}>
      {payslip && <div>
        <PayslipSummary payslip={payslip} />
        <div className="mt-4 grid gap-4 sm:grid-cols-2">
          <div>
            <PayslipLine label="Basic salary" value={currency(payslip.basic)} />
            <PayslipLine label="Allowances" value={currency(payslip.allowances)} />
            <PayslipLine label="Gross" value={currency(payslip.gross)} strong />
          </div>
          <div>
            <PayslipLine label="PAYE" value={currency(payslip.paye)} />
            <PayslipLine label="NSSF" value={currency(payslip.nssf)} />
            <PayslipLine label="SHA" value={currency(payslip.sha)} />
            <PayslipLine label="Housing Levy" value={currency(payslip.ahl)} />
            <PayslipLine label="Other" value={currency(payslip.other)} />
            <PayslipLine label="Total deductions" value={currency(payslip.deductions)} strong />
          </div>
        </div>
        {payslip.illustrative && (
          <p className="mt-4 rounded-lg bg-warning/[0.07] px-3 py-2 text-[11px] text-[#8A5A05]">
            This payslip contains illustrative statutory figures.
          </p>
        )}
      </div>}
    </Modal>
  );
}
