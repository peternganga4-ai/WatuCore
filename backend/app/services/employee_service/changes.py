"""Updating employee records (deactivation lives in deactivation.py)."""

from sqlalchemy import func

from app.core.errors import PermissionError_, ValidationError
from app.core.permissions import Permission
from app.extensions import db
from app.models import Employee
from app.services.audit_service import audit
from app.services.employee_views import employee_view
from .scoping import SALARY_FIELDS, _validated_department, _validated_position, get_scoped


def update_employee(principal, employee_id: int, payload: dict) -> dict:
    emp = get_scoped(principal, employee_id)
    org_id = principal.organisation_id

    if "email" in payload:
        email = payload["email"].strip().lower()
        # Work emails are unique per tenant because logins are linked to employees by email.
        clash = db.session.query(Employee.id).filter(
            Employee.organisation_id == org_id,
            func.lower(Employee.email) == email,
            Employee.id != emp.id).first()
        if clash:
            raise ValidationError({"email": ["Another employee already uses this email."]})
        payload["email"] = email

    # Referenced ids are re-checked against the caller's tenant; request ids are never trusted.
    if "department_id" in payload:
        dept = _validated_department(org_id, payload["department_id"])
        payload["department_id"] = dept.id if dept else None
    if "position_id" in payload:
        pos = _validated_position(org_id, payload["position_id"])
        payload["position_id"] = pos.id if pos else None
    if payload.get("manager_id"):
        manager = db.session.query(Employee).filter_by(
            id=payload["manager_id"], organisation_id=org_id).one_or_none()
        if not manager:
            raise ValidationError({"managerId": ["Select a manager who belongs to your organisation."]})
        if manager.id == emp.id:
            raise ValidationError({"managerId": ["An employee cannot be their own manager."]})
        payload["manager_name"] = manager.full_name

    # Salary changes are restricted to roles that may see salary at all.
    if SALARY_FIELDS & set(payload) and not principal.has(Permission.EMPLOYEE_VIEW_SALARY):
        raise PermissionError_("Your role cannot change compensation details.")

    emergency = payload.pop("emergency", None) or {}
    changed = []
    for field, value in list(payload.items()):
        # Employee numbers are permanent identifiers and never change after creation.
        if field in {"emergency", "employee_number"}:
            continue
        if hasattr(emp, field) and getattr(emp, field) != value:
            setattr(emp, field, value)
            changed.append(field)
    if emergency:
        for key, attr in (("name", "emergency_name"), ("relationship", "emergency_relationship"),
                          ("phone", "emergency_phone")):
            if key in emergency and emergency[key] != getattr(emp, attr):
                setattr(emp, attr, emergency[key])
                changed.append(attr)

    # The audit lists changed field names only, never their values.
    if changed:
        audit("employee.updated", actor=principal.user, resource_type="employee",
              resource_id=emp.id, summary=f"Updated {emp.full_name}: {', '.join(sorted(changed))}",
              organisation_id=org_id)
    db.session.commit()
    return employee_view(principal, emp)
