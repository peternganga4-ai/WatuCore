// Sidebar sections for HR managers and company admins.
// Navigation shapes the UI only; the API authorises every request.

export const HR_MANAGER_NAV = [
  { label: 'Overview', items: [{ to: '/app/dashboard', label: 'Dashboard', icon: 'LayoutDashboard' }] },
  {
    label: 'Workforce',
    items: [
      { to: '/app/employees', label: 'Employees', icon: 'Users' },
      { to: '/app/attendance', label: 'Attendance', icon: 'CalendarCheck' },
      { to: '/app/leave', label: 'Leave Management', icon: 'CalendarOff', badge: 'leave' },
      { to: '/app/recruitment', label: 'Recruitment', icon: 'UserPlus' },
      { to: '/app/performance', label: 'Performance', icon: 'Target' },
      { to: '/app/requests', label: 'Employee Requests', icon: 'Inbox' },
    ],
  },
  {
    label: 'Finance',
    items: [{ to: '/app/payroll', label: 'Payroll', icon: 'Wallet' }],
  },
  {
    label: 'Insights',
    items: [
      { to: '/app/reports', label: 'Reports & Analytics', icon: 'BarChart3' },
      { to: '/app/audit', label: 'Audit log', icon: 'ScrollText' },
    ],
  },
  {
    label: 'Account',
    items: [
      { to: '/app/payslips', label: 'My Payslips', icon: 'Wallet' },
      { to: '/app/documents', label: 'My Documents', icon: 'FolderOpen' },
      { to: '/app/settings', label: 'Settings', icon: 'Settings' },
      { to: '/app/announcements', label: 'Announcements', icon: 'Megaphone' },
      { to: '/app/notifications', label: 'Notifications', icon: 'Bell', badge: 'notifications' },
      { to: '/app/help', label: 'Help & Support', icon: 'LifeBuoy' },
    ],
  },
];

export const COMPANY_ADMIN_NAV = [
  { label: 'Overview', items: [{ to: '/app/dashboard', label: 'Dashboard', icon: 'LayoutDashboard' }] },
  {
    label: 'Workforce',
    items: [
      { to: '/app/employees', label: 'Employees', icon: 'Users' },
      { to: '/app/attendance', label: 'Attendance', icon: 'CalendarCheck' },
      { to: '/app/leave', label: 'Leave Management', icon: 'CalendarOff', badge: 'leave' },
      { to: '/app/recruitment', label: 'Recruitment', icon: 'UserPlus' },
      { to: '/app/performance', label: 'Performance', icon: 'Target' },
      { to: '/app/requests', label: 'Employee Requests', icon: 'Inbox' },
    ],
  },
  { label: 'Finance', items: [{ to: '/app/payroll', label: 'Payroll', icon: 'Wallet' }] },
  {
    label: 'Insights',
    items: [
      { to: '/app/reports', label: 'Reports & Analytics', icon: 'BarChart3' },
      { to: '/app/audit', label: 'Audit log', icon: 'ScrollText' },
    ],
  },
  {
    label: 'Account',
    items: [
      { to: '/app/payslips', label: 'My Payslips', icon: 'Wallet' },
      { to: '/app/documents', label: 'My Documents', icon: 'FolderOpen' },
      { to: '/app/settings', label: 'Settings', icon: 'Settings' },
      { to: '/app/users', label: 'User management', icon: 'Users' },
      { to: '/app/announcements', label: 'Announcements', icon: 'Megaphone' },
      { to: '/app/notifications', label: 'Notifications', icon: 'Bell', badge: 'notifications' },
      { to: '/app/help', label: 'Help & Support', icon: 'LifeBuoy' },
    ],
  },
];
