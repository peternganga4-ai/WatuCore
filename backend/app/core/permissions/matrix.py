"""The role -> permission matrix and its lookup."""

from app.core.permissions.admin_grants import COMPANY_ADMIN_GRANTS, HR_MANAGER_GRANTS
from app.core.permissions.catalogue import Permission
from app.core.permissions.roles import Role
from app.core.permissions.staff_grants import (
    DEPT_MANAGER_GRANTS, EMPLOYEE_GRANTS, PAYROLL_OFFICER_GRANTS)

# The single source of truth for authorisation. The Flask API is the security
# boundary: the frontend's route guards are only a usability layer.
ROLE_PERMISSIONS: dict[str, set[Permission]] = {
    Role.SUPER_ADMIN.value: set(Permission),  # platform operator — cross-tenant
    Role.COMPANY_ADMIN.value: COMPANY_ADMIN_GRANTS,
    Role.HR_MANAGER.value: HR_MANAGER_GRANTS,
    Role.DEPT_MANAGER.value: DEPT_MANAGER_GRANTS,
    Role.PAYROLL_OFFICER.value: PAYROLL_OFFICER_GRANTS,
    Role.EMPLOYEE.value: EMPLOYEE_GRANTS,
}


def permissions_for(role: str) -> set[Permission]:
    # Unknown roles get nothing: deny by default.
    return ROLE_PERMISSIONS.get(role, set())
