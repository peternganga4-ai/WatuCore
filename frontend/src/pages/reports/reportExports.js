import { exportToCsv } from '../../utils/export';

// CSV exports of the rows currently in view (spreadsheet formulas are neutralised by exportToCsv).

export const exportWorkforce = (rows) => exportToCsv('workforce-report', rows, [
  ['Employee ID', 'employeeId'], ['Name', 'name'], ['Department', 'department'],
  ['Position', 'position'], ['Employment type', 'employmentType'], ['Status', 'status'],
]);

export const exportAttendance = (rows) => exportToCsv('attendance-report', rows, [
  ['Employee ID', 'employeeId'], ['Name', 'name'], ['Department', 'department'],
  ['Date', 'date'], ['Check in', 'checkIn'], ['Check out', 'checkOut'], ['Status', 'status'],
]);

export const exportPayroll = (rows) => exportToCsv('payroll-report', rows, [
  ['Period', 'period'], ['Run date', 'runDate'], ['Employees', 'employees'],
  ['Gross pay', 'gross'], ['Deductions', 'deductions'], ['Net pay', 'net'], ['Status', 'status'],
]);

export const exportLeave = (rows) => exportToCsv('leave-report', rows, [
  ['Employee ID', 'employeeId'], ['Name', 'name'], ['Department', 'department'],
  ['Type', 'type'], ['Start date', 'start'], ['End date', 'end'], ['Days', 'days'], ['Status', 'status'],
]);
