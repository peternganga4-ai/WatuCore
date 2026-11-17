import { ROLES } from './constants';

/**
 * Navigation + route permissions per role.
 * This is UX shaping only. The Flask API must re-authorise every request —
 * frontend guards must never be treated as the security boundary.
 */

export const NAV_BY_ROLE = {
  hr_manager: [
    { label: 'Overview', items: [{ to: '/app/dashboard', label: 'Dashboard', icon: 'LayoutDashboard' }] },
    {
      label: 'Workforce',
      items: [
        { to: '/app/employees', label: 'Employees', icon: 'Users' },
        { to: '/app/attendance', label: 'Attendance', icon: 'CalendarCheck' },
        { to: '/app/leave', label: 'Leave Management', icon: 'CalendarOff', badge: 'leave' },
        { to: '/app/recruitment', label: 'Recruitment', icon: 'UserPlus' },
        { to: '/app/performance', label: 'Performance', icon: 'Target' },
      ],
    },
    {
      label: 'Finance',
      items: [{ to: '/app/payroll', label: 'Payroll', icon: 'Wallet' }],
    },
    {
      label: 'Insights',
      items: [{ to: '/app/reports', label: 'Reports & Analytics', icon: 'BarChart3' }],
    },
    {
      label: 'Account',
      items: [
        { to: '/app/settings', label: 'Settings', icon: 'Settings' },
        { to: '/app/notifications', label: 'Notifications', icon: 'Bell', badge: 'notifications' },
        { to: '/app/help', label: 'Help & Support', icon: 'LifeBuoy' },
      ],
    },
  ],
  company_admin: [
    { label: 'Overview', items: [{ to: '/app/dashboard', label: 'Dashboard', icon: 'LayoutDashboard' }] },
    {
      label: 'Workforce',
      items: [
        { to: '/app/employees', label: 'Employees', icon: 'Users' },
        { to: '/app/attendance', label: 'Attendance', icon: 'CalendarCheck' },
        { to: '/app/leave', label: 'Leave Management', icon: 'CalendarOff', badge: 'leave' },
        { to: '/app/recruitment', label: 'Recruitment', icon: 'UserPlus' },
        { to: '/app/performance', label: 'Performance', icon: 'Target' },
      ],
    },
    { label: 'Finance', items: [{ to: '/app/payroll', label: 'Payroll', icon: 'Wallet' }] },
    { label: 'Insights', items: [{ to: '/app/reports', label: 'Reports & Analytics', icon: 'BarChart3' }] },
    {
      label: 'Account',
      items: [
        { to: '/app/settings', label: 'Settings', icon: 'Settings' },
        { to: '/app/users', label: 'User management', icon: 'Users' },
        { to: '/app/notifications', label: 'Notifications', icon: 'Bell', badge: 'notifications' },
        { to: '/app/help', label: 'Help & Support', icon: 'LifeBuoy' },
      ],
    },
  ],
  dept_manager: [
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
        { to: '/app/notifications', label: 'Notifications', icon: 'Bell', badge: 'notifications' },
        { to: '/app/help', label: 'Help & Support', icon: 'LifeBuoy' },
      ],
    },
  ],
  payroll_officer: [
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
        { to: '/app/notifications', label: 'Notifications', icon: 'Bell', badge: 'notifications' },
        { to: '/app/help', label: 'Help & Support', icon: 'LifeBuoy' },
      ],
    },
  ],
  employee: [
    { label: 'Overview', items: [{ to: '/app/dashboard', label: 'Dashboard', icon: 'LayoutDashboard' }] },
    {
      label: 'Self Service',
      items: [
        { to: '/app/profile', label: 'My Profile', icon: 'UserCircle' },
        { to: '/app/attendance', label: 'Attendance', icon: 'CalendarCheck' },
        { to: '/app/leave', label: 'My Leave', icon: 'CalendarOff' },
        { to: '/app/payroll', label: 'My Payslips', icon: 'Wallet' },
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
  ],
  super_admin: [
    { label: 'Platform', items: [{ to: '/app/platform', label: 'Platform Overview', icon: 'Globe' }] },
    {
      label: 'Administration',
      items: [
      ],
    },
    {
      label: 'Account',
      items: [
        { to: '/app/notifications', label: 'Notifications', icon: 'Bell', badge: 'notifications' },
        { to: '/app/help', label: 'Help & Support', icon: 'LifeBuoy' },
      ],
    },
  ],
};

export const ROLE_LABELS = ROLES.reduce((acc, r) => ({ ...acc, [r.id]: r.label }), {});

// Which role can open which route prefix.
export const ROUTE_ACCESS = {
  '/app/dashboard': ['hr_manager', 'company_admin', 'dept_manager', 'payroll_officer', 'employee'],
  '/app/platform': ['super_admin'],
  '/app/employees': ['hr_manager', 'company_admin', 'dept_manager', 'payroll_officer'],
  '/app/employees/new': ['hr_manager', 'company_admin'],
  '/app/attendance': ['hr_manager', 'company_admin', 'dept_manager', 'employee'],
  '/app/leave': ['hr_manager', 'company_admin', 'dept_manager', 'employee'],
  '/app/payroll': ['hr_manager', 'company_admin', 'payroll_officer', 'employee'],
  '/app/recruitment': ['hr_manager', 'company_admin'],
  '/app/performance': ['hr_manager', 'company_admin', 'dept_manager', 'employee'],
  '/app/reports': ['hr_manager', 'company_admin', 'dept_manager', 'payroll_officer'],
  '/app/settings': ['hr_manager', 'company_admin'],
  '/app/users': ['company_admin'],
  '/app/profile': ['hr_manager', 'company_admin', 'dept_manager', 'payroll_officer', 'employee'],
  '/app/notifications': ['hr_manager', 'company_admin', 'dept_manager', 'payroll_officer', 'employee', 'super_admin'],
  '/app/announcements': ['hr_manager', 'company_admin', 'dept_manager', 'payroll_officer', 'employee'],
  '/app/help': ['hr_manager', 'company_admin', 'dept_manager', 'payroll_officer', 'employee', 'super_admin'],
};

export function canAccess(role, pathname) {
  const match = Object.keys(ROUTE_ACCESS)
    .filter((p) => pathname === p || pathname.startsWith(`${p}/`))
    .sort((a, b) => b.length - a.length)[0];
  if (!match) return true;
  return ROUTE_ACCESS[match].includes(role);
}
