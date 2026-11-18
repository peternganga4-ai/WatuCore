// Mock platform administration data for the Super Admin experience.
export const tenants = [
  { id: 'org-savanna', name: 'Savanna Tech Group', plan: 'Growth', employees: 22, seats: 150, status: 'Active', mrr: 78000, renewal: '2027-02-28', health: 'Healthy' },
  { id: 'org-lakeview', name: 'Lakeview Logistics', plan: 'Enterprise', employees: 186, seats: 320, status: 'Active', mrr: 245000, renewal: '2027-05-31', health: 'Healthy' },
  { id: 'org-naivas', name: 'Naivas Retail', plan: 'Enterprise', employees: 412, seats: 600, status: 'Active', mrr: 398000, renewal: '2027-01-31', health: 'At Risk' },
  { id: 'org-mtaji', name: 'Mtaji Capital', plan: 'Starter', employees: 11, seats: 25, status: 'Trial', mrr: 0, renewal: '2026-12-02', health: 'Trial' },
  { id: 'org-bora', name: 'Bora Health Clinic', plan: 'Growth', employees: 34, seats: 60, status: 'Active', mrr: 52000, renewal: '2027-03-15', health: 'Healthy' },
  { id: 'org-tuji', name: 'Tujenge Contractors', plan: 'Starter', employees: 8, seats: 25, status: 'Suspended', mrr: 0, renewal: '2026-10-31', health: 'Churn Risk' },
];

export const platformStats = {
  tenants: 6,
  activeTenants: 5,
  totalEmployees: 673,
  mrr: 773000,
  uptime: 99.97,
  apiRequests: 1240000,
};

export const revenueTrend = [
  { label: 'Jun', value: 612000 }, { label: 'Jul', value: 648000 }, { label: 'Aug', value: 690000 },
  { label: 'Sep', value: 712000 }, { label: 'Oct', value: 745000 }, { label: 'Nov', value: 773000 },
];

export const auditLogs = [
  { id: 'al-1', action: 'Employee record updated', actor: 'Amina Wanjiru', target: 'STG-0118 · Brian Otieno', ip: '197.232.44.18', time: '2026-11-13T08:42:00', severity: 'info' },
  { id: 'al-2', action: 'Payroll run approved', actor: 'Naomi Kariuki', target: 'October 2026 · KES 5,104,000', ip: '197.232.44.21', time: '2026-11-11T17:38:00', severity: 'warning' },
  { id: 'al-3', action: 'Role permission changed', actor: 'Peter Njoroge', target: 'Faith Achieng → Department Manager', ip: '197.232.44.09', time: '2026-11-10T15:12:00', severity: 'warning' },
  { id: 'al-4', action: 'Failed login attempt', actor: 'unknown', target: 'admin@savannatech.co.ke', ip: '41.90.22.114', time: '2026-11-10T02:18:00', severity: 'danger' },
  { id: 'al-5', action: 'Employee deactivated', actor: 'Amina Wanjiru', target: 'STG-0250 · Anne Njeri', ip: '197.232.44.18', time: '2026-11-07T11:02:00', severity: 'info' },
  { id: 'al-6', action: 'Database backup completed', actor: 'System', target: 'Nightly snapshot · 412 MB', ip: '10.0.0.4', time: '2026-11-12T02:04:00', severity: 'info' },
  { id: 'al-7', action: 'Bulk data export', actor: 'Wanjiku Kamau', target: 'Payroll register (October)', ip: '197.232.44.31', time: '2026-11-11T13:55:00', severity: 'warning' },
];

export const integrations = [
  { id: 'email', name: 'Email delivery', provider: 'SMTP / SendGrid', status: 'Connected', lastSync: '2026-11-13T08:00:00', description: 'Transactional email for invites, payslips and notifications.' },
  { id: 'sms', name: 'SMS gateway', provider: 'Africa’s Talking', status: 'Connected', lastSync: '2026-11-13T07:30:00', description: 'OTP and leave approval alerts to Kenyan numbers.' },
  { id: 'biometric', name: 'Biometric attendance', provider: 'ZKTeco K40 devices', status: 'Connected', lastSync: '2026-11-13T08:15:00', description: 'Fingerprint clock-in sync from 3 branch devices.' },
  { id: 'accounting', name: 'Accounting software', provider: 'QuickBooks Online', status: 'Disconnected', lastSync: null, description: 'Push approved payroll journals to your ledger.' },
  { id: 'mpesa', name: 'M-Pesa disbursement', provider: 'Safaricom Daraja', status: 'Pending', lastSync: null, description: 'Salary and expense payouts via B2C. Requires licensed partner setup.' },
];
