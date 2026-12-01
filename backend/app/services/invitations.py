"""Invitation lifecycle: issue, resend, activate.

Reuses the existing hashed, single-use EmailVerificationToken (purpose
"invite"); only the SHA-256 of the token is stored. Rules:
- An invitation link is valid for exactly 24 hours (UTC), regardless of the
  email-verification setting.
- Issuing a new invitation (resend) revokes every earlier unused one at once.
- Activation is refused for an expired, used, revoked or unknown token, and
  for an account that is no longer a pending invitation (already active, or
  deactivated by an administrator: a leftover link must not reactivate it).
- The token identifies only the account; role and employee link come from the
  account itself, so nothing in the activation request can change them.
"""

import hashlib

from app.core.errors import TokenError
from app.extensions import db
from app.models import EmailVerificationToken, User
from app.services.audit_service import audit
from app.services.people_notifications import invitation_accepted
from app.utils.dates import naive_utcnow

INVITATION_HOURS = 24
INVALID = "This invitation link is invalid or has already been used."
EXPIRED = "This invitation has expired. Ask your administrator to send a new one."
PENDING_STATUS = "Pending Verification"


def _outstanding(user_id: int):
    return db.session.query(EmailVerificationToken).filter(
        EmailVerificationToken.user_id == user_id, EmailVerificationToken.purpose == "invite",
        EmailVerificationToken.consumed_at.is_(None))


def issue_invitation(user: User) -> str:
    """Revoke any unused invitation for this account, then create a fresh 24-hour one."""
    from app.services.auth_service import create_account_token

    _outstanding(user.id).update({"consumed_at": naive_utcnow()}, synchronize_session=False)
    return create_account_token(user, purpose="invite", hours=INVITATION_HOURS)


def is_pending_invitation(user: User) -> bool:
    has_invite = db.session.query(EmailVerificationToken.id).filter_by(
        user_id=user.id, purpose="invite").first() is not None
    return has_invite and user.status == PENDING_STATUS and not user.email_verified


def _token_record(raw_token: str | None):
    if not raw_token or len(raw_token) > 256:
        raise TokenError(INVALID)
    record = db.session.query(EmailVerificationToken).filter_by(
        token_hash=hashlib.sha256(raw_token.encode()).hexdigest(), purpose="invite").one_or_none()
    if record is None or record.consumed_at is not None:
        raise TokenError(INVALID)
    if not record.is_valid:  # unused but past its 24-hour expiry
        raise TokenError(EXPIRED)
    return record


def activate_invitation(raw_token: str | None, password: str) -> dict:
    record = _token_record(raw_token)
    user = db.session.get(User, record.user_id)
    if user is None or user.status != PENDING_STATUS or user.email_verified:
        raise TokenError(INVALID)
    from app.schemas.auth import RegisterCompanySchema
    RegisterCompanySchema._password_strength(password)
    user.set_password(password)
    user.email_verified = True
    user.is_active = True
    user.status = "Active"
    record.consumed_at = naive_utcnow()
    invitation_accepted(user)  # same transaction as the activation
    audit("auth.invitation_accepted", actor=user, resource_type="user", resource_id=user.id,
          summary="Invitation accepted", organisation_id=user.organisation_id)
    db.session.commit()
    return {"message": "Invitation accepted. You can now sign in.", "email": user.email}
