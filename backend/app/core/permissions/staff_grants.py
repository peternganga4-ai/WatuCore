"""Permissions granted to department managers, payroll officers and employees."""

from app.core.permissions.catalogue import Permission


# Department managers act within their own department only (see employee scoping)
# and have no access to employee documents.
DEPT_MANAGER_GRANTS: set[Permission] = {
    Permission.ORG_VIEW,
    Permission.EMPLOYEE_VIEW_DEPARTMENT,
    Permission.ATTENDANCE_VIEW_DEPARTMENT,
    Permission.ATTENDANCE_CLOCK_SELF,
    Permission.LEAVE_APPLY_SELF,
    Permission.LEAVE_VIEW_DEPARTMENT,
    Permission.LEAVE_APPROVE,
    Permission.PAYSLIP_VIEW_SELF,
    Permission.PERFORMANCE_VIEW_DEPARTMENT,
    Permission.PERFORMANCE_VIEW_SELF,
    Permission.PERFORMANCE_REVIEW,
    Permission.REPORTS_VIEW,
    Permission.ANNOUNCEMENT_VIEW,
    Permission.NOTIFICATION_VIEW_SELF,
}


# Payroll officers see every employee's pay to prepare runs, but cannot approve them:
# approval needs PAYROLL_APPROVE and a different person (maker-checker).
PAYROLL_OFFICER_GRANTS: set[Permission] = {
    Permission.ORG_VIEW,
    Permission.EMPLOYEE_VIEW_ANY,
    Permission.EMPLOYEE_VIEW_SALARY,
    Permission.ATTENDANCE_CLOCK_SELF,
    Permission.LEAVE_APPLY_SELF,
    Permission.PAYROLL_VIEW,
    Permission.PAYROLL_RUN,
    Permission.PAYSLIP_VIEW_SELF,
    Permission.REPORTS_VIEW,
    Permission.ANNOUNCEMENT_VIEW,
    Permission.NOTIFICATION_VIEW_SELF,
}


# Employees act on their own linked record only; services enforce the ownership.
EMPLOYEE_GRANTS: set[Permission] = {
    Permission.ORG_VIEW,
    Permission.ATTENDANCE_CLOCK_SELF,
    Permission.LEAVE_APPLY_SELF,
    Permission.PAYSLIP_VIEW_SELF,
    Permission.PERFORMANCE_VIEW_SELF,
    Permission.ANNOUNCEMENT_VIEW,
    Permission.NOTIFICATION_VIEW_SELF,
}
