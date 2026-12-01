"""Listing and inviting users."""

from sqlalchemy import func
import secrets

from app.core.errors import ConflictError, NotFoundError
from app.core.permissions import Role
from app.core.role_delegation import (require_department_link, require_tenant_context,
                                      validate_role_assignment)
from app.extensions import db
from app.models import User
from app.services.audit_service import audit
from app.services.employee_links import linkable_employee
from app.services.invitations import INVITATION_HOURS, issue_invitation
from app.services.security_events import EMAIL_UNAVAILABLE, note_unavailable_email


def list_users(principal, *, q=None, role=None, status=None) -> list[dict]:
    # Pinned to one tenant; a super admin must name an organisation explicitly.
    query = db.session.query(User).filter(User.organisation_id == require_tenant_context(principal))
    if role:
        query = query.filter(User.role == role)
    if status:
        query = query.filter(User.status == status)
    if q:
        like = f"%{q.strip()}%"
        query = query.filter(db.or_(User.name.ilike(like), User.email.ilike(like)))
    return [u.to_dict() for u in query.order_by(User.name).all()]


def get_user(principal, user_id: int) -> User:
    user = db.session.query(User).filter_by(
        id=user_id, organisation_id=require_tenant_context(principal)).one_or_none()
    if not user:
        raise NotFoundError("That user could not be found.")
    return user


def invite_user(principal, payload: dict) -> dict:
    org_id = require_tenant_context(principal)
    validate_role_assignment(principal.role, payload["role"])
    email = payload["email"].strip().lower()
    # Emails are unique across tenants. The generic reply and audited attempt stop this
    # endpoint from revealing other companies' staff.
    if db.session.query(User.id).filter(func.lower(User.email) == email).first():
        note_unavailable_email(principal)
        raise ConflictError(EMAIL_UNAVAILABLE)

    employee = None
    if payload.get("employee_id"):  # tenant, existing-link and email checks
        employee = linkable_employee(principal, payload["employee_id"], email)
    if payload["role"] == Role.DEPT_MANAGER.value:
        require_department_link(employee)

    # Never shown to anyone: the invitee sets a real password through the invitation link.
    temp_password = secrets.token_urlsafe(32)
    user = User(
        organisation_id=org_id,
        employee_id=employee.id if employee else None,
        name=payload["name"].strip(),
        email=email,
        role=payload["role"],
        title=payload.get("title"),
        status="Pending Verification",
        is_active=False,
        email_verified=False,
        must_change_password=True,
    )
    user.set_password(temp_password)
    user.must_change_password = True
    db.session.add(user)
    db.session.flush()
    from app.services.invitation_delivery import deliver_invitation, delivery_message
    invitation = issue_invitation(user)
    delivery = deliver_invitation(principal, user, invitation)

    audit("user.invited", actor=principal.user, resource_type="user", resource_id=user.id,
          summary=f"Invited {user.name} as {user.role}"
          + (f" linked to employee {employee.employee_number}" if employee else ""),
          organisation_id=org_id)
    db.session.commit()
    data = {**user.to_dict(), "delivery": delivery,
            "message": delivery_message(delivery, INVITATION_HOURS, resend=False)}
    # Local development only, so invitations can be tested without an SMTP server.
    if __import__("flask").current_app.debug:
        data["activationToken"] = invitation
    return data
