"""Self-service account changes: password and profile."""

from app.core.errors import ValidationError
from app.extensions import db
from app.models import RefreshToken, User
from app.services.login_protection import record_failed_attempt, reject_if_locked
from app.utils.dates import naive_utcnow


def change_password(user: User, payload: dict) -> dict:
    # A stolen session must not be able to guess the real password: wrong current
    # passwords count toward the normal account lockout (see login_protection).
    reject_if_locked(user)
    if not user.check_password(payload["current_password"]):
        record_failed_attempt(user)
        # 422 (a form error), not 401, which clients treat as an expired session.
        raise ValidationError({"currentPassword": ["Your current password is incorrect."]})
    user.failed_login_count = 0
    user.set_password(payload["new_password"])
    # Revoke refresh tokens; session_guard also rejects older access tokens, so
    # every device, including this one, must sign in again with the new password.
    db.session.query(RefreshToken).filter(
        RefreshToken.user_id == user.id, RefreshToken.revoked_at.is_(None)
    ).update({"revoked_at": naive_utcnow()})
    from app.services.audit_service import audit

    audit("auth.password_changed", actor=user, resource_type="user", resource_id=user.id,
          summary="Password changed", organisation_id=user.organisation_id)
    db.session.commit()
    return {"message": "Password updated. Please sign in again with your new password."}


def update_profile(user: User, payload: dict) -> dict:
    for field, value in payload.items():
        setattr(user, field, value)
    db.session.commit()
    return user.to_dict()
