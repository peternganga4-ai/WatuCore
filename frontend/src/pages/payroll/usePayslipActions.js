import { useState } from 'react';
import { useAction } from '../../hooks/useAsync';
import { payrollService } from '../../services/payroll';
import { printPayslipDocument } from './printPayslip';

/** The payslip shown in the modal, and how it is opened and printed. */
export function usePayslipViewer(data, toast) {
  const [payslip, setPayslip] = useState(null);

  const openPayslip = async (row) => {
    const period = data?.totals?.period || 'current';
    const slip = await payrollService.payslip(row.employeeRef || row.employeeId, period);
    setPayslip({ ...slip, employeeName: row.name, department: row.department });
  };

  const openSelfPayslip = async (row) => {
    try {
      // No employee id: the API returns the caller's own payslip, from released runs only.
      const slip = await payrollService.payslip(null, row.period);
      setPayslip({ ...slip, employeeName: slip.name });
    } catch (err) {
      toast.error(err?.message || 'Could not load this payslip.');
    }
  };

  const printPayslip = () => {
    if (!payslip) return;
    printPayslipDocument(payslip);
    toast.info('Print view opened in a new tab.');
  };

  const close = () => setPayslip(null);

  return { payslip, openPayslip, openSelfPayslip, printPayslip, close };
}

/** The "Process payroll" dialog. The server recalculates every statutory figure. */
export function useRunPayroll(toast) {
  const [runOpen, setRunOpen] = useState(false);
  // TODO: default to the current period; these fixed dates go stale after November 2026.
  const [runForm, setRunForm] = useState({ period: 'November 2026', payDate: '2026-11-28', confirm: false });
  const runAction = useAction((payload) => payrollService.process(payload));

  const submitRun = async () => {
    if (!runForm.confirm) return toast.warning('Tick the confirmation box before processing payroll.');
    await runAction.run({ period: runForm.period, payDate: runForm.payDate });
    toast.success(
      `${runForm.period} payroll is being processed. Statutory figures will be recalculated server-side.`,
      'Run started',
    );
    setRunOpen(false);
    setRunForm({ ...runForm, confirm: false });
  };

  return { runOpen, setRunOpen, runForm, setRunForm, pending: !!runAction.pending, submitRun };
}
