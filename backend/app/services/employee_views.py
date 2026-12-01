"""Role-appropriate views of an employee record."""

from app.core.permissions import Permission

# Personal details that a department manager does not need in order to manage
# someone's work (data minimisation under Kenya's Data Protection Act, 2019).
# HR, admins and payroll (EMPLOYEE_VIEW_ANY) and the employee themselves keep them.
PERSONAL_FIELDS = ("gender", "dob", "nationality", "address", "county", "emergency",
                   "personalEmail")


def employee_view(principal, employee) -> dict:
    """Serialise an employee for this caller: salary and bank details only for
    roles allowed to see pay, personal details only for HR-level roles or self."""
    data = employee.to_dict(include_salary=principal.has(Permission.EMPLOYEE_VIEW_SALARY))
    is_self = employee.id == principal.employee_id
    if not (principal.has(Permission.EMPLOYEE_VIEW_ANY) or is_self):
        for field in PERSONAL_FIELDS:
            data.pop(field, None)
    return data
