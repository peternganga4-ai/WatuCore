import { currency } from '../../utils/format';
import { printDocument } from '../../utils/export';
import { escapeHtml } from '../../utils/html';

const ILLUSTRATIVE_NOTE = '<p class="muted" style="margin-top:28px">Illustrative statutory figures; '
  + 'verify current payroll configuration before payment.</p>';

/** Opens a printable payslip. */
export function printPayslipDocument(payslip) {
  // Every value is escaped: employee-entered text must never run as markup.
  const fmt = (v) => escapeHtml(currency(v));
  const who = [payslip.employeeName, payslip.employeeId, payslip.department].map(escapeHtml);
  printDocument(
    `Payslip ${payslip.employeeName}`,
    `<h1>Payslip — ${escapeHtml(payslip.period)}</h1>
       <p class="muted">${who.join(' · ')}</p>
       <h2>Earnings</h2>
       <table><tr><th>Item</th><th>Amount (KES)</th></tr>
       <tr><td>Basic salary</td><td>${fmt(payslip.basic)}</td></tr>
       <tr><td>Allowances</td><td>${fmt(payslip.allowances)}</td></tr>
       <tr><td><strong>Gross</strong></td><td><strong>${fmt(payslip.gross)}</strong></td></tr></table>
       <h2>Deductions</h2>
       <table><tr><th>Item</th><th>Amount (KES)</th></tr>
       <tr><td>PAYE</td><td>${fmt(payslip.paye)}</td></tr>
       <tr><td>NSSF</td><td>${fmt(payslip.nssf)}</td></tr>
       <tr><td>SHA</td><td>${fmt(payslip.sha)}</td></tr>
       <tr><td>Affordable Housing Levy</td><td>${fmt(payslip.ahl)}</td></tr>
       <tr><td>Other</td><td>${fmt(payslip.other)}</td></tr>
       <tr><td><strong>Total deductions</strong></td>
       <td><strong>${fmt(payslip.deductions)}</strong></td></tr></table>
       <h2>Net pay</h2>
       <p style="font-size:20px;font-weight:700;color:#241B63">${fmt(payslip.net)}</p>
       ${payslip.illustrative ? ILLUSTRATIVE_NOTE : ''}`
  );
}
