"""Issuing access/refresh tokens and one-time account tokens."""

from datetime import timedelta
from flask import current_app, request
import hashlib
import secrets

from app.extensions import db
from app.models import EmailVerificationToken, RefreshToken, User
from app.services.session_guard import token_claims
from app.utils.dates import utcnow
from app.utils.request_ip import client_ip as _client_ip


def _user_agent() -> str | None:
    return (request.headers.get("User-Agent") or "")[:300] or None


def _issue_tokens(user: User) -> dict:
    """Create a short-lived access token plus a rotating refresh token.

    The refresh token is registered in the database so it can be revoked on
    logout, password change, or an administrator's role change.
    """
    from flask_jwt_extended import create_access_token, create_refresh_token

    access = create_access_token(identity=str(user.id), additional_claims=token_claims(user))
    refresh = create_refresh_token(identity=str(user.id))
    from flask_jwt_extended.utils import decode_token  # local import keeps startup light

    decoded = decode_token(refresh)
    expires = utcnow() + current_app.config["JWT_REFRESH_TOKEN_EXPIRES"]
    db.session.add(
        RefreshToken(
            user_id=user.id,
            jti=decoded["jti"],
            expires_at=expires.replace(tzinfo=None),
            user_agent=_user_agent(),
            ip_address=_client_ip(),
        )
    )
    db.session.commit()
    return {
        "accessToken": access,
        "refreshToken": refresh,
        "expiresIn": int(current_app.config["JWT_ACCESS_TOKEN_EXPIRES"].total_seconds()),
    }


def create_account_token(user: User, purpose="verify_email", hours: int | None = None) -> str:
    raw = secrets.token_urlsafe(40)
    hours = hours or current_app.config["EMAIL_VERIFICATION_HOURS"]
    expires = utcnow() + timedelta(hours=hours)  # UTC, stored naive
    # Only the SHA-256 is stored, so a leaked row cannot be replayed as a link.
    db.session.add(EmailVerificationToken(
        user_id=user.id, token_hash=hashlib.sha256(raw.encode()).hexdigest(),
        expires_at=expires.replace(tzinfo=None), purpose=purpose))
    return raw
