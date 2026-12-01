"""Signing in and out."""

from datetime import datetime, timezone

from app.core.errors import AuthenticationError, PermissionError_
from app.extensions import db
from app.models import AccessTokenBlocklist, RefreshToken, User
from app.services.login_protection import password_matches, record_failed_attempt, reject_if_locked
from app.utils.dates import naive_utcnow
from app.utils.request_ip import client_ip as _client_ip
from .tokens import _issue_tokens


def login(payload: dict) -> dict:
    email = (payload["email"] or "").strip().lower()
    password = payload["password"]

    user = db.session.query(User).filter(db.func.lower(User.email) == email).one_or_none()
    if user is not None:
        reject_if_locked(user)  # before the password check: see login_protection

    # Same message and the same bcrypt cost for an unknown email and a wrong
    # password, so neither the reply nor its timing reveals which emails exist.
    if not password_matches(user, password):
        if user is not None:
            record_failed_attempt(user)
        raise AuthenticationError("Invalid email or password.")

    # Account state is reported only after a correct password, so these messages
    # never confirm that an email address exists.
    if not user.is_active or user.status != "Active":
        raise AuthenticationError("This account is not active. Contact your administrator.")
    if not user.email_verified:
        raise AuthenticationError("Verify your email address before signing in.")

    if user.organisation and not user.organisation.is_active:
        raise PermissionError_("This organisation's workspace is suspended. Contact support.")

    user.failed_login_count = 0
    user.locked_until = None
    user.last_login_at = naive_utcnow()
    user.last_login_ip = _client_ip()

    from app.services.audit_service import audit

    audit("auth.login", actor=user, resource_type="user", resource_id=user.id,
          summary=f"{user.name} signed in", organisation_id=user.organisation_id)
    db.session.commit()

    tokens = _issue_tokens(user)
    return {"user": user.to_dict(), **tokens}


def logout(access_jti: str | None, access_exp: int | None, refresh_token_value: str | None = None) -> dict:
    from flask_jwt_extended import decode_token

    # Block the access token until it would expire anyway, so a copy stops working now.
    if access_jti:
        expires = datetime.fromtimestamp(access_exp, tz=timezone.utc) if access_exp else None
        if expires:
            exists = db.session.query(AccessTokenBlocklist.id).filter_by(jti=access_jti).first()
            if not exists:
                db.session.add(
                    AccessTokenBlocklist(
                        jti=access_jti,
                        token_type="access",
                        expires_at=expires.replace(tzinfo=None),
                    )
                )

    # Revoke the refresh token too, or it could mint new access tokens after sign-out.
    if refresh_token_value:
        try:
            decoded = decode_token(refresh_token_value)
            record = db.session.query(RefreshToken).filter_by(jti=decoded["jti"]).one_or_none()
            if record and record.revoked_at is None:
                record.revoked_at = naive_utcnow()
        except Exception:  # noqa: BLE001 - a junk refresh token is already useless
            pass

    db.session.commit()
    return {"message": "You have been signed out."}
