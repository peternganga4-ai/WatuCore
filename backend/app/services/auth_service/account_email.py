"""Account emails (verification, invitations) and email verification."""

from flask import current_app
import hashlib

from app.core.errors import TokenError
from app.extensions import db
from app.models import EmailVerificationToken, User
from app.services.mailer import send_email
from app.utils.dates import naive_utcnow


def send_account_email(email: str, token: str, name: str, purpose="verify_email") -> str:
    """Email a verification or invitation link; returns the mailer's SENT or LOGGED."""
    from urllib.parse import quote
    from app.services.invitations import INVITATION_HOURS

    page = "activate-invitation" if purpose == "invite" else "verify-email"
    url = f"{current_app.config['FRONTEND_URL'].rstrip('/')}/{page}?token={quote(token)}"
    invite = purpose == "invite"
    subject = "Accept your Watucore invitation" if invite else "Verify your Watucore account"
    action = ("Choose a password and activate your account" if invite
              else "Verify your Watucore account")
    # Invitations always last INVITATION_HOURS; the email must state the real expiry.
    hours = INVITATION_HOURS if invite else current_app.config["EMAIL_VERIFICATION_HOURS"]
    return send_email(email, subject,
               f"Hello {name},\n\n{action} using this link:\n{url}\n\n"
               f"This link expires in {hours} hours.")


def verify_email(raw_token: str | None) -> dict:
    if not raw_token or len(raw_token) > 256:
        raise TokenError("This verification link is invalid or expired.")
    token_hash = hashlib.sha256(raw_token.encode()).hexdigest()
    record = db.session.query(EmailVerificationToken).filter_by(
        token_hash=token_hash, purpose="verify_email").one_or_none()
    if record is None or not record.is_valid:
        raise TokenError("This verification link is invalid or expired.")
    user = db.session.get(User, record.user_id)
    if user is None or user.status == "Inactive":
        raise TokenError("This account is no longer active.")
    record.consumed_at = naive_utcnow()
    user.email_verified = True
    user.status = "Active"
    user.is_active = True
    from app.services.audit_service import audit
    audit("auth.email_verified", actor=user, resource_type="user", resource_id=user.id,
          summary="Email address verified", organisation_id=user.organisation_id)
    db.session.commit()
    return {"message": "Email verified. You can now sign in.", "email": user.email}
