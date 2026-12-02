"""Which employees an attendance viewer may see.

Company-wide viewers see everyone (optionally one department). Department viewers see
their department; one without a department sees only their own record, never the
whole company and never every department-less employee.
"""

from sqlalchemy import false, true

from app.core.permissions import Permission
from app.models import Employee


def employee_filter(principal, department_id=None):
    """SQL condition on Employee for the employees this caller may see."""
    if principal.has(Permission.ATTENDANCE_VIEW_ANY):
        return Employee.department_id == int(department_id) if department_id else true()
    if principal.department_id is not None:
        return Employee.department_id == principal.department_id
    if principal.employee_id is not None:
        return Employee.id == principal.employee_id
    return false()


def payroll_summary(principal, latest_run) -> tuple:
    """(net total, period) of the latest run, only for callers allowed to see payroll."""
    if not principal.has(Permission.PAYROLL_VIEW):
        return None, None
    return (latest_run.net_total, latest_run.period) if latest_run else (0, None)
