"""Sending invitation emails and reporting honestly what happened.

Rules:
- The API never says "sent" for an email that was only written to the
  development log; the response carries delivery "sent" or "logged".
- A provider failure returns 502 and rolls back the whole operation, so a
  resend keeps the previous link valid and a new invitation creates no
  account. The failure itself is audited in its own transaction.
- One account can be re-invited at most once per INVITATION_RESEND_SECONDS.
"""

from datetime import datetime, timedelta, timezone

from flask import current_app

from app.core.errors import EmailDeliveryError, RateLimitedError
from app.extensions import db
from app.models import EmailVerificationToken
from app.services.audit_service import audit
from app.services.mailer import SENT


def delivery_message(delivery: str, hours: int, *, resend: bool) -> str:
    what = "A new invitation" if resend else "The invitation"
    if delivery == SENT:
        return f"{what} was emailed. It expires in {hours} hours."
    return (f"{what} was created but NOT emailed: email delivery is not configured, "
            "so the message was written to the server log only.")


def deliver_invitation(principal, user, token: str) -> str:
    """Email the invitation link; on provider failure roll back, audit, and raise."""
    from app.services.auth_service import send_account_email

    name, user_id = user.name, user.id
    try:
        return send_account_email(user.email, token, name, purpose="invite")
    except EmailDeliveryError:
        db.session.rollback()
        audit("user.invitation_delivery_failed", actor=principal.user, resource_type="user",
              resource_id=user_id, summary=f"Invitation email to {name} could not be delivered",
              organisation_id=principal.organisation_id)
        db.session.commit()
        raise


def ensure_resend_allowed(user, hours: int) -> None:
    """Refuse a resend while the newest invitation is younger than the cool-down."""
    newest = (db.session.query(EmailVerificationToken.expires_at)
              .filter_by(user_id=user.id, purpose="invite")
              .order_by(EmailVerificationToken.expires_at.desc()).first())
    if newest is None:
        return
    expires_at = newest[0]
    # PostgreSQL returns aware values and SQLite naive UTC: compare both as aware UTC.
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    issued_at = expires_at - timedelta(hours=hours)  # tokens store expiry, not issue time
    wait = current_app.config["INVITATION_RESEND_SECONDS"]
    if datetime.now(timezone.utc) - issued_at < timedelta(seconds=wait):
        raise RateLimitedError(f"An invitation was sent moments ago. Wait {wait} seconds "
                               "before sending another.")
