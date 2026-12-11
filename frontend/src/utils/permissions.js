import { ROLES } from './constants.js';

/**
 * Navigation + route permissions per role.
 * This is UX shaping only. The Flask API must re-authorise every request —
 * frontend guards must never be treated as the security boundary.
 */

export { NAV_BY_ROLE } from './navigation/index.js';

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
  // Personal payslips only (GET /payroll/me); no payroll-management rights.
  '/app/payslips': ['hr_manager', 'company_admin', 'dept_manager', 'payroll_officer', 'employee'],
  '/app/recruitment': ['hr_manager', 'company_admin'],
  '/app/performance': ['hr_manager', 'company_admin', 'dept_manager', 'employee'],
  '/app/reports': ['hr_manager', 'company_admin', 'dept_manager', 'payroll_officer'],
  // The company audit trail; the API still checks audit:view and scopes rows to the company.
  '/app/audit': ['hr_manager', 'company_admin'],
  '/app/settings': ['hr_manager', 'company_admin'],
  '/app/users': ['company_admin'],
  '/app/profile': ['hr_manager', 'company_admin', 'dept_manager', 'payroll_officer', 'employee'],
  '/app/notifications': [
    'hr_manager', 'company_admin', 'dept_manager', 'payroll_officer', 'employee', 'super_admin',
  ],
  '/app/announcements': ['hr_manager', 'company_admin', 'dept_manager', 'payroll_officer', 'employee'],
  // Own documents (any tenant role with an employee record); HR review desk below.
  '/app/documents': ['hr_manager', 'company_admin', 'dept_manager', 'payroll_officer', 'employee'],
  '/app/requests': ['hr_manager', 'company_admin'],
  '/app/help': ['hr_manager', 'company_admin', 'dept_manager', 'payroll_officer', 'employee', 'super_admin'],
};

export function canAccess(role, pathname) {
  const match = Object.keys(ROUTE_ACCESS)
    .filter((p) => pathname === p || pathname.startsWith(`${p}/`))
    .sort((a, b) => b.length - a.length)[0];
  if (!match) return true;
  return ROUTE_ACCESS[match].includes(role);
}

/** Where a role lands after signing in or when a page sends it "home". */
export function homePath(role) {
  return role === 'super_admin' ? '/app/platform' : '/app/dashboard';
}

/** A remembered in-app page is reused only when this role may open it. */
export function landingPath(role, from) {
  const usable = typeof from === 'string' && from.startsWith('/app/') && canAccess(role, from);
  return usable ? from : homePath(role);
}
