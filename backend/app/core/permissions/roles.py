"""Roles, their display labels, and which roles may approve leave."""

from enum import Enum


class Role(str, Enum):
    """The six roles the frontend already represents (src/utils/constants.js)."""

    SUPER_ADMIN = "super_admin"
    COMPANY_ADMIN = "company_admin"
    HR_MANAGER = "hr_manager"
    DEPT_MANAGER = "dept_manager"
    PAYROLL_OFFICER = "payroll_officer"
    EMPLOYEE = "employee"

    @classmethod
    def values(cls) -> list[str]:
        return [r.value for r in cls]


ROLE_LABELS: dict[str, str] = {
    Role.SUPER_ADMIN.value: "Super Admin",
    Role.COMPANY_ADMIN.value: "Company Admin",
    Role.HR_MANAGER.value: "HR Manager",
    Role.DEPT_MANAGER.value: "Department Manager",
    Role.PAYROLL_OFFICER.value: "Payroll Officer",
    Role.EMPLOYEE.value: "Employee",
}

# Roles that may approve leave for other people. Employees may never approve
# their own request, and department managers only see their own department.
LEAVE_APPROVER_ROLES = {
    Role.COMPANY_ADMIN.value,
    Role.HR_MANAGER.value,
    Role.DEPT_MANAGER.value,
}
