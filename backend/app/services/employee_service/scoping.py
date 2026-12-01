"""Tenant/department scoping and employee lookup."""

from sqlalchemy import func

from app.core.errors import NotFoundError, ValidationError
from app.core.permissions import Permission
from app.extensions import db
from app.models import Department, Employee, Position


SALARY_FIELDS = {"basic_salary", "basicSalary", "allowances", "bank_name", "bankName",
                 "bank_account", "bankAccount", "salary_frequency", "salaryFrequency"}


# Scoping
# ---------------------------------------------------------------------------
def scope_query(principal, query=None):
    """Every employee query starts here. A department manager only ever sees
    their own department; everybody else is limited to the tenant."""
    query = query if query is not None else db.session.query(Employee)
    query = query.filter(Employee.organisation_id == principal.organisation_id,
                         Employee.deleted_at.is_(None))
    if principal.has(Permission.EMPLOYEE_VIEW_ANY):
        return query
    if principal.has(Permission.EMPLOYEE_VIEW_DEPARTMENT) and principal.department_id:
        return query.filter(Employee.department_id == principal.department_id)
    if principal.employee_id:
        return query.filter(Employee.id == principal.employee_id)
    return query.filter(db.false())


def get_scoped(principal, employee_id: int) -> Employee:
    emp = scope_query(principal).filter(Employee.id == employee_id).one_or_none()
    if not emp:
        # Same 404 whether it does not exist or belongs to another tenant — never
        # leak the existence of another company's records.
        raise NotFoundError("That employee could not be found.")
    return emp


def resolve_employee(principal, reference) -> Employee:
    """Accepts a numeric id or the human employee number (STG-0118)."""
    if reference is None:
        if principal.employee_id:
            return get_scoped(principal, principal.employee_id)
        raise ValidationError(message="An employee is required for this action.")
    query = scope_query(principal)
    if str(reference).isdigit():
        emp = query.filter(Employee.id == int(reference)).one_or_none()
    else:
        emp = query.filter(func.lower(Employee.employee_number) == str(reference).lower()).one_or_none()
    if not emp:
        raise NotFoundError("That employee could not be found.")
    return emp


# Numbers & listing
# ---------------------------------------------------------------------------
def next_employee_number(organisation_id: int) -> str:
    prefix = "EMP"
    existing = [r[0] for r in db.session.query(Employee.employee_number).filter(
        Employee.organisation_id == organisation_id).all()]
    numbers = []
    for ref in existing:
        tail = ref.rsplit("-", 1)[-1]
        if tail.isdigit():
            numbers.append(int(tail))
    return f"{prefix}-{(max(numbers) + 1) if numbers else 1:04d}"


# Create / update
# ---------------------------------------------------------------------------
def _validated_department(organisation_id: int, department_id) -> Department | None:
    if not department_id:
        return None
    dept = db.session.query(Department).filter_by(
        id=department_id, organisation_id=organisation_id).one_or_none()
    if not dept:
        raise ValidationError({"departmentId": ["Select a department that belongs to your organisation."]})
    return dept


def _validated_position(organisation_id: int, position_id) -> Position | None:
    if not position_id:
        return None
    pos = db.session.query(Position).filter_by(
        id=position_id, organisation_id=organisation_id).one_or_none()
    if not pos:
        raise ValidationError({"positionId": ["Select a position that belongs to your organisation."]})
    return pos
