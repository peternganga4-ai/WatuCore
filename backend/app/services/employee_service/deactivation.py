"""Deactivating an employee record: their logins stop working at once, and HR,
admins and the direct manager are told (people_notifications.employee_deactivated)."""

from datetime import date

from app.core.errors import PermissionError_
from app.core.permissions import Permission
from app.extensions import db
from app.models import User
from app.services.audit_service import audit
from app.services.people_notifications import employee_deactivated
from app.utils.dates import naive_utcnow
from .scoping import get_scoped


def deactivate_employee(principal, employee_id: int, payload: dict) -> dict:
    emp = get_scoped(principal, employee_id)
    if not principal.has(Permission.EMPLOYEE_DEACTIVATE):
        raise PermissionError_("Your role cannot deactivate employees.")
    if emp.id == principal.employee_id:
        raise PermissionError_("You cannot deactivate your own employee record.")

    emp.status = "Deactivated"
    emp.is_active = False
    emp.exit_date = payload.get("effective_date") or date.today()
    if payload.get("reason"):
        note = f"Deactivated {date.today().isoformat()}: {payload['reason']}"
        emp.notes = f"{emp.notes or ''}\n{note}".strip()

    # Their login must stop working immediately, not at next token refresh.
    accounts = db.session.query(User).filter(User.employee_id == emp.id).all()
    for account in accounts:
        account.is_active = False
        account.status = "Inactive"
        from app.models import RefreshToken

        db.session.query(RefreshToken).filter(
            RefreshToken.user_id == account.id, RefreshToken.revoked_at.is_(None)
        ).update({"revoked_at": naive_utcnow()})

    employee_deactivated(emp, principal.user)  # after the logins above are disabled
    audit("employee.deactivated", actor=principal.user, resource_type="employee",
          resource_id=emp.id, summary=f"Deactivated {emp.full_name} ({emp.employee_number})",
          organisation_id=principal.organisation_id)
    db.session.commit()
    return {"message": f"{emp.full_name} has been deactivated.",
            "employee": emp.to_dict(include_salary=False)}
