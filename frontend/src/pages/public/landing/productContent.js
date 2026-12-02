import {
  Users, CalendarCheck, CalendarOff, Wallet, UserPlus, Target, BarChart3, Bell,
} from 'lucide-react';

// Marketing copy for the public landing page (product sections).

export const heroStats = [
  ['10', 'HR modules in one platform'],
  ['6', 'Built-in role profiles'],
  ['1', 'Source of truth for people data'],
];

export const features = [
  ['One employee record', 'Every module reads and writes the same employee profile, '
    + 'so a promotion updates payroll, attendance and reporting at once.'],
  ['Real-time dashboard', 'Headcount, attendance rate, pending approvals and payroll value '
    + 'in one view the moment you sign in.'],
  ['Approvals that move', 'Leave, payroll and requisitions route to the right approver by role '
    + 'and department — with a full decision history.'],
  ['Export-ready reporting', 'Board packs, audit requests and statutory returns generated '
    + 'from live data rather than rebuilt in Excel.'],
  ['Mobile-first self service',
    'Staff check attendance, request leave and download payslips from their phone.'],
  ['Configurable to your org', 'Leave types, pay items, departments, job grades and permissions '
    + 'all configured per company.'],
];

export const modules = [
  {
    icon: Users, name: 'Employee Management',
    body: 'A single staff record with documents, contracts and org structure.',
  },
  { icon: CalendarCheck, name: 'Attendance', body: 'Clock-in/out, biometric sync, QR kiosk and exceptions.' },
  { icon: CalendarOff, name: 'Leave', body: 'Entitlements, balances and multi-level approvals.' },
  { icon: Wallet, name: 'Payroll', body: 'Runs, payslips, allowances and statutory deductions.' },
  { icon: UserPlus, name: 'Recruitment', body: 'Job postings, candidate pipeline and interview scheduling.' },
  { icon: Target, name: 'Performance', body: 'Goals, reviews, ratings and department scorecards.' },
  { icon: BarChart3, name: 'Reports', body: 'Workforce, attendance, payroll and leave analytics.' },
  { icon: Bell, name: 'Notifications', body: 'Leave, payroll, performance and announcement alerts.' },
];

export const benefits = [
  {
    title: 'Cut payroll prep from days to hours',
    body: 'One register feeds every payslip, every statutory line '
      + 'and every export — with allowances and deductions reconciled in one place.',
  },
  {
    title: 'Stop losing leave and attendance data',
    body: 'Balances recalculate automatically after every approval, '
      + 'and exceptions are flagged the same day they happen.',
  },
  {
    title: 'Give managers real visibility',
    body: 'Department heads see only their people, and see them clearly: '
      + 'headcount, attendance, goals and review status.',
  },
];

export const beforeAfter = [
  ['Payroll preparation', '4 days', '4 hours'],
  ['Payslip distribution', 'Manual, by email', 'Automatic, in-app'],
  ['Leave balance reconciliation', 'Spreadsheet', 'Recalculated instantly'],
  ['Statutory schedule prep', 'Rebuilt each month', 'Generated in one click'],
];
