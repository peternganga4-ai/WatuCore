"""Updating, resetting and deactivating users."""

from app.core.errors import PermissionError_
from app.core.password_policy import generate_temporary_password
from app.core.permissions import Role
from app.core.role_delegation import require_department_link, validate_role_assignment
from app.extensions import db
from app.models import Employee
from app.services.account_notifications import password_reset_by_admin, role_changed
from app.services.audit_service import audit
from app.services.employee_links import link_employee, unlink_employee
from app.utils.dates import naive_utcnow
from .users import get_user


def _apply_employee_link(principal, user, payload: dict, role: str) -> None:
    """Link or unlink (employee_links: tenant, email, no replacement; audited), then make
    sure a department manager is still linked to an employee with a department."""
    if "employee_id" in payload:
        employee_id = payload["employee_id"]
        if employee_id is None:
            unlink_employee(principal, user, role)
        else:
            link_employee(principal, user, employee_id)
    if role == Role.DEPT_MANAGER.value and (payload.get("role") or "employee_id" in payload):
        require_department_link(db.session.query(Employee).filter_by(
            id=user.employee_id, organisation_id=principal.organisation_id).one_or_none())


def update_user(principal, user_id: int, payload: dict) -> dict:
    user = get_user(principal, user_id)
    new_role, old_role = payload.get("role"), user.role
    if new_role:
        validate_role_assignment(principal.role, new_role)
    # Admins cannot demote or deactivate themselves; another admin must do it.
    if user.id == principal.id and new_role and new_role != principal.role:
        raise PermissionError_("You cannot change your own role.")
    if user.id == principal.id and payload.get("status") not in (None, "Active"):
        raise PermissionError_("You cannot deactivate your own account.")
    _apply_employee_link(principal, user, payload, new_role or old_role)

    for key, value in payload.items():
        if key in {"name", "title", "avatar", "status", "role"} and value is not None:
            setattr(user, key, value)
    if payload.get("status"):
        user.is_active = payload["status"] == "Active"
        # Deactivation also stops refresh, so no session can be renewed.
        if not user.is_active:
            from app.models import RefreshToken

            db.session.query(RefreshToken).filter(
                RefreshToken.user_id == user.id, RefreshToken.revoked_at.is_(None)
            ).update({"revoked_at": naive_utcnow()}, synchronize_session=False)

    role_changed(user, old_role, new_role)
    audit("user.updated", actor=principal.user, resource_type="user", resource_id=user.id,
          summary=f"Updated account {user.name}", organisation_id=principal.organisation_id)
    if new_role and new_role != old_role:
        audit("user.role_changed", actor=principal.user, resource_type="user",
              resource_id=user.id, organisation_id=principal.organisation_id,
              summary=f"Role of {user.name} changed from {old_role} to {new_role}")
    db.session.commit()
    return user.to_dict()


def reset_user_password(principal, user_id: int, payload: dict) -> dict:
    user = get_user(principal, user_id)
    new_password = payload.get("password") or generate_temporary_password()
    user.set_password(new_password)
    user.must_change_password = True
    user.failed_login_count = 0
    user.locked_until = None

    # A reset ends every session: refresh tokens are revoked and the password stamp changes.
    from app.models import RefreshToken

    db.session.query(RefreshToken).filter(
        RefreshToken.user_id == user.id, RefreshToken.revoked_at.is_(None)
    ).update({"revoked_at": naive_utcnow()}, synchronize_session=False)

    password_reset_by_admin(user)
    audit("user.password_reset", actor=principal.user, resource_type="user",
          resource_id=user.id, summary=f"Password reset for {user.name}",
          organisation_id=principal.organisation_id)
    db.session.commit()
    return {"message": f"Password reset. {user.name} will be asked to change it at next login.",
            "temporaryPassword": new_password if not payload.get("password") else None}


def deactivate_user(principal, user_id: int) -> dict:
    if user_id == principal.id:
        raise PermissionError_("You cannot deactivate your own account.")
    user = get_user(principal, user_id)
    # No token revocation needed here: every request re-checks is_active.
    user.is_active = False
    user.status = "Inactive"
    audit("user.deactivated", actor=principal.user, resource_type="user", resource_id=user.id,
          summary=f"Deactivated account {user.name}", organisation_id=principal.organisation_id)
    db.session.commit()
    return {"message": f"{user.name}'s account has been deactivated."}
