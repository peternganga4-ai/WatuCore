"""Employees an administrator may attach a login to (feeds the employee selector)."""

from app.extensions import db
from app.models import Employee, User


def list_linkable_employees(organisation_id: int) -> list[dict]:
    """Active, non-deleted employees of this tenant that no login is linked to yet.

    Minimal fields only (no salary, ID numbers or personal details): enough to
    pick the right person and to see whether they qualify as a department
    manager (departmentId).
    """
    linked = db.session.query(User.employee_id).filter(User.employee_id.isnot(None))
    rows = (db.session.query(Employee)
            .filter(Employee.organisation_id == organisation_id,
                    Employee.deleted_at.is_(None),
                    Employee.is_active.is_(True),
                    Employee.id.notin_(linked))
            .order_by(Employee.first_name, Employee.last_name)
            .all())
    return [{"id": e.id, "name": e.full_name, "employeeNumber": e.employee_number,
             "email": e.email, "department": e.department_name, "departmentId": e.department_id}
            for e in rows]
