"""Creating employee records (onboarding)."""

from sqlalchemy import func

from app.core.errors import ConflictError, ValidationError
from app.extensions import db
from app.models import Employee, User
from app.services.audit_service import audit
from app.services.employee_links import auto_link_new_employee
from app.services.security_events import EMAIL_UNAVAILABLE, note_unavailable_email
from .records import _new_employee_record, _seed_leave_balances
from .scoping import _validated_department, _validated_position, next_employee_number


def create_employee(principal, payload: dict) -> dict:
    org_id = principal.organisation_id
    email = payload["email"].strip().lower()
    if db.session.query(Employee.id).filter(
            Employee.organisation_id == org_id,
            func.lower(Employee.email) == email).first():
        raise ValidationError({"email": ["An employee with this email already exists."]})
    # A login with this email may already exist. Same tenant and not yet linked: it is
    # linked below (invite-first onboarding). Anywhere else: the neutral message.
    login = db.session.query(User).filter(func.lower(User.email) == email).one_or_none()
    if login and (login.organisation_id != org_id or login.employee_id is not None):
        note_unavailable_email(principal)
        raise ValidationError({"email": [EMAIL_UNAVAILABLE]})

    number = (payload.get("employee_number") or "").strip() or next_employee_number(org_id)
    if db.session.query(Employee.id).filter(
            Employee.organisation_id == org_id,
            func.lower(Employee.employee_number) == number.lower()).first():
        raise ConflictError("That employee number is already in use.")

    dept = _validated_department(org_id, payload.get("department_id"))
    position = _validated_position(org_id, payload.get("position_id"))

    manager = None
    if payload.get("manager_id"):
        manager = db.session.query(Employee).filter_by(
            id=payload["manager_id"], organisation_id=org_id).one_or_none()
        if not manager:
            raise ValidationError({"managerId": ["Select a manager who belongs to your organisation."]})

    emp = _new_employee_record(org_id, number, email, payload, dept, position, manager)
    db.session.add(emp)
    db.session.flush()

    _seed_leave_balances(org_id, emp)

    audit("employee.created", actor=principal.user, resource_type="employee", resource_id=emp.id,
          summary=f"Created {emp.full_name} ({emp.employee_number})", organisation_id=org_id)
    auto_link_new_employee(principal, emp)  # same transaction, audited
    db.session.commit()
    return emp.to_dict(include_salary=True)
