"""Administrator actions on pending invitations."""

from flask import current_app

from app.core.errors import ConflictError
from app.extensions import db
from app.services.admin_service import get_user
from app.services.audit_service import audit
from app.services.invitation_delivery import (deliver_invitation, delivery_message,
                                              ensure_resend_allowed)
from app.services.invitations import INVITATION_HOURS, is_pending_invitation, issue_invitation


def resend_invitation(principal, user_id: int) -> dict:
    """Send a fresh 24-hour invitation; every earlier link stops working immediately.

    The account, its role and its employee link are untouched: only the token is
    replaced. get_user() enforces the tenant (and organisation context). Delivery
    rules (throttle, honest status, rollback on failure) live in invitation_delivery.
    """
    user = get_user(principal, user_id)
    if not is_pending_invitation(user):
        raise ConflictError("Only pending invitations can be resent.")
    ensure_resend_allowed(user, INVITATION_HOURS)
    token = issue_invitation(user)
    delivery = deliver_invitation(principal, user, token)
    audit("user.invitation_resent", actor=principal.user, resource_type="user", resource_id=user.id,
          summary=f"Invitation resent to {user.name}", organisation_id=principal.organisation_id)
    db.session.commit()
    result = {"message": delivery_message(delivery, INVITATION_HOURS, resend=True),
              "delivery": delivery}
    if current_app.debug:  # local development only, as for new invitations
        result["activationToken"] = token
    return result
