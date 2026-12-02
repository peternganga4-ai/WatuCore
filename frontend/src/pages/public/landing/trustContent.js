import { ShieldCheck, Lock, Server, FileKey } from 'lucide-react';

// Marketing copy for the public landing page (security, pricing, scenarios).

export const security = [
  { icon: Lock, title: 'Role-based access control', body: 'Six built-in roles — Super Admin, '
    + 'Company Admin, HR Manager, Department Manager, Payroll Officer and Employee.' },
  { icon: FileKey, title: 'Audit trail on every change', body: 'Who changed what, from which IP and when. '
    + 'Designed for Data Protection Act 2019 accountability.' },
  { icon: Server, title: 'Tenant isolation by design', body: 'Every record is scoped to an organisation. '
    + 'Company data never crosses tenant boundaries.' },
  { icon: ShieldCheck, title: 'Session and password policy', body: 'Configurable password rules, '
    + 'session timeouts and two-factor authentication settings.' },
];

export const plans = [
  {
    name: 'Starter', price: 150, unit: 'per employee / month',
    blurb: 'For small teams getting off spreadsheets.',
    features: ['Up to 25 employees', 'Employee records & directory', 'Attendance & leave', 'Basic reports',
      'Email support'],
  },
  {
    name: 'Growth', price: 280, unit: 'per employee / month', popular: true,
    blurb: 'For growing companies running real HR operations.',
    features: ['Up to 150 employees', 'Everything in Starter', 'Payroll with statutory deductions',
      'Recruitment pipeline', 'Performance reviews', 'Priority support'],
  },
  {
    name: 'Enterprise', price: null, unit: 'custom pricing',
    blurb: 'For multi-branch and multi-entity organisations.',
    features: ['Unlimited employees', 'Everything in Growth', 'Multi-branch & departments',
      'Biometric integrations', 'Custom reports', 'Dedicated success manager'],
  },
];

// Illustrative scenarios only, labelled as such on the page. Watucore has no published
// customer quotes yet: never attribute these to real or fictional named people or companies.
export const testimonials = [
  { quote: 'Payslips used to take our finance team four days a month. We now close payroll in an afternoon, '
    + 'and staff get their payslips on their phone.',
  name: 'Finance director', role: 'Illustrative scenario', initials: 'FD' },
  { quote: 'Leave requests were living in three different WhatsApp groups. Now everything is approved '
    + 'in one place and balances are never wrong.',
  name: 'Head of people', role: 'Illustrative scenario', initials: 'HP' },
  { quote: 'As a branch manager I only see my own team. That focus is exactly what I needed — '
    + 'I approve leave in minutes instead of chasing head office.',
  name: 'Branch manager', role: 'Illustrative scenario', initials: 'BM' },
];
