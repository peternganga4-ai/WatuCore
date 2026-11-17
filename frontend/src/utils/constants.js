export const EMPLOYMENT_TYPES = ['Full-time', 'Part-time', 'Contract', 'Internship'];
export const EMPLOYMENT_STATUS = ['Active', 'Probation', 'On Leave', 'Suspended', 'Deactivated'];
export const DEPARTMENTS = [
  'Engineering',
  'Finance',
  'Human Resources',
  'Sales',
  'Marketing',
  'Operations',
  'Customer Support',
  'Legal',
];
export const LEAVE_TYPES = ['Annual', 'Sick', 'Casual', 'Maternity', 'Paternity', 'Compassionate', 'Study'];
export const PAYROLL_ITEMS = [
  { code: 'PAYE', label: 'PAYE (Pay As You Earn)' },
  { code: 'NSSF', label: 'NSSF' },
  { code: 'SHA', label: 'SHA (Social Health Authority)' },
  { code: 'AHL', label: 'Affordable Housing Levy' },
];
export const PIPELINE_STAGES = ['Applied', 'Shortlisted', 'Interviewed', 'Offered', 'Hired'];
export const ROLES = [
  { id: 'super_admin', label: 'Super Admin', scope: 'Platform' },
  { id: 'company_admin', label: 'Company Administrator', scope: 'Organisation' },
  { id: 'hr_manager', label: 'HR Manager', scope: 'Organisation' },
  { id: 'dept_manager', label: 'Department Manager', scope: 'Department' },
  { id: 'payroll_officer', label: 'Payroll Officer', scope: 'Finance' },
  { id: 'employee', label: 'Employee', scope: 'Self' },
];
