import { currency, dateShort } from '../../../utils/format.js';

/**
 * Display text for the payslip card from the API's payslipStatus. Unreleased
 * payroll has no amount, so it is shown as a status, never as "Ksh 0".
 */
export function payslipCard(summary) {
  const period = summary.payslipPeriod;
  switch (summary.payslipStatus) {
    case 'released':
      return {
        value: currency(summary.nextPayslipAmount),
        hint: summary.nextPayslip ? `${period} · paid ${dateShort(summary.nextPayslip)}` : period,
      };
    case 'pending': {
      // The newer run awaits approval; the last released payslip stays visible.
      const last = summary.lastPayslip;
      if (!last) return { value: 'Pending', hint: `${period} payroll is not yet approved` };
      return { value: currency(last.net), hint: `${last.period} · ${period} pending approval` };
    }
    case 'no_salary':
      return { value: 'Not set up', hint: 'No salary configured — contact HR' };
    default:
      return { value: 'Not processed', hint: 'No payroll has been released for you yet' };
  }
}

/** The leave card shows the Annual balance; without one, the leave page has each type. */
export function leaveCard(summary) {
  if (summary.leaveBalance == null) {
    return { value: '—', suffix: '', hint: 'See Leave for each leave type' };
  }
  return { value: summary.leaveBalance, suffix: ' days',
    hint: `${summary.leaveBalanceType} leave available to request` };
}
