"""Linking login accounts to employee records (one login per employee, same tenant).

A link gives the login that employee's payslips, leave and personal record, so:
- the employee must belong to the caller's organisation (never trusted from input);
- it must not already belong to another login;
- the login's email must equal the employee's email (case-insensitive), so a
  typo can never hand one person another person's records;
- an existing link is never silently replaced: unlink first (both audited);
- a department manager keeps their link (their scope is its department).
Refused attempts are audited (no emails or other personal data in summaries).
"""

from app.core.errors import ConflictError, ValidationError
from app.core.permissions import Role
from app.extensions import db
from app.models import Employee, User
from app.services.account_notifications import employee_linked, employee_unlinked
from app.services.audit_service import audit

LINK_KEY = "employeeRef"


def _invalid(message: str) -> ValidationError:
    # Field error for forms, plus the same top-level message for screens without the field.
    return ValidationError({LINK_KEY: [message]}, message=message)


def _audit(principal, action: str, user_id, summary: str, status: str = "success") -> None:
    audit(action, actor=principal.user, resource_type="user", resource_id=user_id,
          summary=summary, organisation_id=principal.organisation_id, status=status)


def _refuse(principal, user_id, reason: str, error: Exception):
    _audit(principal, "user.employee_link_refused", user_id, reason, status="security")
    db.session.commit()  # keep the audit row; the caller's request then fails
    raise error


def linkable_employee(principal, employee_id: int, email: str, user_id=None) -> Employee:
    """Return the tenant's employee if this login may be linked to it, else refuse."""
    employee = db.session.query(Employee).filter_by(
        id=employee_id, organisation_id=principal.organisation_id, deleted_at=None,
        is_active=True).one_or_none()
    if employee is None:
        _refuse(principal, user_id, "Employee record not found in this organisation",
                _invalid("Select an employee from your organisation."))
    owner = db.session.query(User.id).filter_by(employee_id=employee.id).first()
    if owner and owner.id != user_id:
        _refuse(principal, user_id, f"Employee {employee.employee_number} already has a login",
                ConflictError("That employee already has a login account."))
    if (employee.email or "").strip().lower() != (email or "").strip().lower():
        _refuse(principal, user_id, f"Email does not match employee {employee.employee_number}",
                _invalid("The account email must match the employee record's email."))
    return employee


def link_employee(principal, user: User, employee_id: int) -> Employee:
    if user.employee_id and user.employee_id != employee_id:
        raise ConflictError("Unlink the current employee record before linking another one.")
    employee = linkable_employee(principal, employee_id, user.email, user.id)
    if user.employee_id != employee.id:
        user.employee_id = employee.id
        employee_linked(user)
        _audit(principal, "user.employee_linked", user.id,
               f"{user.name} linked to employee {employee.employee_number}")
    return employee


def unlink_employee(principal, user: User, role_after_change: str) -> None:
    if role_after_change == Role.DEPT_MANAGER.value:
        raise _invalid("Change this user's role first: a department manager must stay "
                       "linked to an employee.")
    if user.employee_id is None:
        return
    number = db.session.query(Employee.employee_number).filter_by(id=user.employee_id).scalar()
    user.employee_id = None
    employee_unlinked(user)
    _audit(principal, "user.employee_unlinked", user.id,
           f"{user.name} unlinked from employee {number}")


def auto_link_new_employee(principal, employee: Employee) -> User | None:
    """On employee creation, link the same-tenant unlinked login with the same email."""
    user = db.session.query(User).filter(
        User.organisation_id == principal.organisation_id, User.employee_id.is_(None),
        db.func.lower(User.email) == (employee.email or "").lower()).one_or_none()
    if user is not None:
        user.employee_id = employee.id
        employee_linked(user)
        _audit(principal, "user.employee_auto_linked", user.id,
               f"{user.name} linked to new employee {employee.employee_number}")
    return user
