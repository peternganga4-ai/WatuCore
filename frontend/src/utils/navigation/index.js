import { HR_MANAGER_NAV, COMPANY_ADMIN_NAV } from './adminNav.js';
import { DEPT_MANAGER_NAV, PAYROLL_OFFICER_NAV, EMPLOYEE_NAV } from './staffNav.js';
import { SUPER_ADMIN_NAV } from './platformNav.js';

/** Sidebar sections per role (UX shaping only; never a security boundary). */
export const NAV_BY_ROLE = {
  hr_manager: HR_MANAGER_NAV,
  company_admin: COMPANY_ADMIN_NAV,
  dept_manager: DEPT_MANAGER_NAV,
  payroll_officer: PAYROLL_OFFICER_NAV,
  employee: EMPLOYEE_NAV,
  super_admin: SUPER_ADMIN_NAV,
};
