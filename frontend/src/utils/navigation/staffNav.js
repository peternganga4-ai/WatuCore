// Sidebar sections for department managers, payroll officers and employees.
// Navigation shapes the UI only; the API authorises every request.

export const DEPT_MANAGER_NAV = [
  { label: 'Overview', items: [{ to: '/app/dashboard', label: 'Dashboard', icon: 'LayoutDashboard' }] },
  {
    label: 'My Department',
    items: [
      { to: '/app/employees', label: 'Department Employees', icon: 'Users' },
      { to: '/app/attendance', label: 'Attendance', icon: 'CalendarCheck' },
      { to: '/app/leave', label: 'Leave Approvals', icon: 'CalendarOff', badge: 'leave' },
      { to: '/app/performance', label: 'Performance Reviews', icon: 'Target' },
    ],
  },
  { label: 'Insights', items: [{ to: '/app/reports', label: 'Reports', icon: 'BarChart3' }] },
  {
    label: 'Account',
    items: [
      { to: '/app/payslips', label: 'My Payslips', icon: 'Wallet' },
      { to: '/app/documents', label: 'My Documents', icon: 'FolderOpen' },
      { to: '/app/announcements', label: 'Announcements', icon: 'Megaphone' },
      { to: '/app/notifications', label: 'Notifications', icon: 'Bell', badge: 'notifications' },
      { to: '/app/help', label: 'Help & Support', icon: 'LifeBuoy' },
    ],
  },
];

export const PAYROLL_OFFICER_NAV = [
  { label: 'Overview', items: [{ to: '/app/dashboard', label: 'Dashboard', icon: 'LayoutDashboard' }] },
  {
    label: 'Payroll',
    items: [
      { to: '/app/payroll', label: 'Payroll Management', icon: 'Wallet' },
      { to: '/app/employees', label: 'Employee Register', icon: 'Users' },
    ],
  },
  { label: 'Insights', items: [{ to: '/app/reports', label: 'Payroll Reports', icon: 'BarChart3' }] },
  {
    label: 'Account',
    items: [
      { to: '/app/payslips', label: 'My Payslips', icon: 'Wallet' },
      { to: '/app/documents', label: 'My Documents', icon: 'FolderOpen' },
      { to: '/app/announcements', label: 'Announcements', icon: 'Megaphone' },
      { to: '/app/notifications', label: 'Notifications', icon: 'Bell', badge: 'notifications' },
      { to: '/app/help', label: 'Help & Support', icon: 'LifeBuoy' },
    ],
  },
];

export const EMPLOYEE_NAV = [
  { label: 'Overview', items: [{ to: '/app/dashboard', label: 'Dashboard', icon: 'LayoutDashboard' }] },
  {
    label: 'Self Service',
    items: [
      { to: '/app/profile', label: 'My Profile', icon: 'UserCircle' },
      { to: '/app/attendance', label: 'Attendance', icon: 'CalendarCheck' },
      { to: '/app/leave', label: 'My Leave', icon: 'CalendarOff' },
      { to: '/app/payroll', label: 'My Payslips', icon: 'Wallet' },
      { to: '/app/documents', label: 'My Documents', icon: 'FolderOpen' },
      { to: '/app/performance', label: 'Performance', icon: 'Target' },
      { to: '/app/announcements', label: 'Announcements', icon: 'Megaphone' },
    ],
  },
  {
    label: 'Account',
    items: [
      { to: '/app/notifications', label: 'Notifications', icon: 'Bell', badge: 'notifications' },
      { to: '/app/help', label: 'Help & Support', icon: 'LifeBuoy' },
    ],
  },
];
