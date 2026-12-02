/**
 * Which employee records the user-management screens offer for linking.
 * Usability only: the backend enforces every rule (tenant, unlinked, email match,
 * department for managers) in services/employee_links.py.
 */
export const DEPT_MANAGER = 'dept_manager';

const sameEmail = (a, b) => (a || '').trim().toLowerCase() === (b || '').trim().toLowerCase();

/** Employees eligible for this role and, when given, this account email. */
export function eligibleEmployees(employees, { role, email } = {}) {
  return (employees || []).filter((employee) =>
    (role !== DEPT_MANAGER || Boolean(employee.departmentId)) &&
    (email === undefined || sameEmail(employee.email, email)));
}

/** "Amina Wanjiru · EMP-0012 · Finance" */
export function employeeLabel(employee) {
  return [employee.name, employee.employeeNumber, employee.department].filter(Boolean).join(' · ');
}

/** Selecting an employee fills the invitation's name and email from their record. */
export function applyEmployee(form, employee) {
  if (!employee) return { ...form, employeeRef: '' };
  return { ...form, employeeRef: employee.id, name: employee.name, email: employee.email };
}
