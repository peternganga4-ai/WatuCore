"""Who may assign which role: an explicit allow-list, never derived from permissions.

Delegation once compared permission sets ("never grant more than you
hold"). That mistook narrower scopes (employee:view_department) and self-service
permissions (attendance:clock_self) for extra power, so company admins could not
invite employees, payroll officers or department managers; and super_admin was
blocked only by accident. The business rules now live here, explicitly:

- Tenant roles are the five roles that belong to an organisation.
- A company admin may assign any tenant role, including co-admins.
- The platform super admin may assign tenant roles, but only through a
  tenant-scoped request (an organisation context is required).
- super_admin itself is never assignable through any API; it is created only
  by protected seed/CLI operations.
- Everyone else (HR, payroll, department managers, employees) assigns nothing.
"""

from app.core.errors import PermissionError_, ValidationError
from app.core.permissions import Role

TENANT_ROLES = frozenset({
    Role.COMPANY_ADMIN.value, Role.HR_MANAGER.value, Role.PAYROLL_OFFICER.value,
    Role.DEPT_MANAGER.value, Role.EMPLOYEE.value,
})

DELEGABLE_ROLES = {
    Role.COMPANY_ADMIN.value: TENANT_ROLES,
    Role.SUPER_ADMIN.value: TENANT_ROLES,
}


def can_assign_role(actor_role: str, target_role: str) -> bool:
    return target_role in DELEGABLE_ROLES.get(actor_role, frozenset())


def validate_role_assignment(actor_role: str, target_role: str) -> None:
    """422 for a role that does not exist; 403 for one this actor may not assign."""
    if target_role not in Role.values():
        raise ValidationError({"role": [f"Unknown role '{target_role}'."]})
    if not can_assign_role(actor_role, target_role):
        raise PermissionError_("You are not allowed to assign that role.")


def require_tenant_context(principal) -> int:
    """Tenant user management must act inside one organisation.

    The platform super admin has no organisation of its own; without this check
    a tenant endpoint would operate on platform-level accounts (organisation_id
    NULL), including other super admins.
    """
    if not principal.organisation_id:
        raise PermissionError_("User management needs an organisation workspace.")
    return principal.organisation_id


def require_department_link(employee) -> None:
    """A department manager's scope is their employee record's department; without
    one the role would silently manage nobody, so the assignment is refused."""
    if employee is None or not employee.department_id:
        reason = "A department manager must be linked to an employee who belongs to a department."
        # The message is repeated at the top level so screens without an employee
        # field (e.g. the invite form) can still show why the role was refused.
        raise ValidationError({"employeeRef": [reason]}, message=reason)
