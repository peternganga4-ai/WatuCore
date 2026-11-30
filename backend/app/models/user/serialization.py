"""The JSON shape of a user account, as the frontend reads it."""

ROLE_LABELS = {
    "super_admin": "Super Admin",
    "company_admin": "Company Administrator",
    "hr_manager": "HR Manager",
    "dept_manager": "Department Manager",
    "payroll_officer": "Payroll Officer",
    "employee": "Employee",
}


def user_to_dict(user, *, include_permissions: bool = True) -> dict:
    """The shape AuthContext stores as `user` (camelCase, as the UI reads it)."""
    from app.core.permissions import permissions_for
    from app.utils.dates import iso

    data = {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "role": user.role,
        "roleLabel": ROLE_LABELS.get(user.role, user.role),
        "title": user.title,
        "phone": user.phone,
        "employeeId": user.employee.employee_number if user.employee else None,
        "employeeRef": user.employee.id if user.employee else None,
        "department": user.employee.department.name if user.employee and user.employee.department else None,
        "departmentId": user.employee.department_id if user.employee else None,
        "orgId": user.organisation_id,
        "organisationName": user.organisation.name if user.organisation else None,
        "avatar": user.avatar,
        "status": user.status,
        "mustChangePassword": bool(user.must_change_password),
        "lastLogin": iso(user.last_login_at),
    }
    if include_permissions:
        data["permissions"] = sorted(p.value for p in permissions_for(user.role))
    return data
