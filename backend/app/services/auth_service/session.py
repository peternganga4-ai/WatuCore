"""Refresh-token rotation and resolving the caller on every request."""

from flask import request

from app.core.errors import AuthenticationError, TokenError
from app.extensions import db
from app.models import Employee, Organisation, RefreshToken, User
from app.services.refresh_rotation import reject_reused_token
from app.utils.dates import naive_utcnow
from .tokens import _issue_tokens


def refresh(refresh_token_value: str | None) -> dict:
    """Rotate the refresh token: the presented one is revoked and a new pair is
    issued. Reuse of a revoked token revokes every token for that user."""
    from flask_jwt_extended import decode_token

    if not refresh_token_value:
        raise TokenError("A refresh token is required.")
    try:
        decoded = decode_token(refresh_token_value)
    except Exception as exc:  # noqa: BLE001 - any decode failure means re-auth
        raise TokenError() from exc

    if decoded.get("type") != "refresh":
        raise TokenError("That is not a refresh token.")

    record = db.session.query(RefreshToken).filter_by(jti=decoded["jti"]).one_or_none()
    if record is None:
        raise TokenError()
    if record.revoked_at is not None:
        reject_reused_token(record, db.session.get(User, record.user_id))  # always raises
    if not record.is_valid:
        raise TokenError("Your session has expired. Please sign in again.")

    user = db.session.get(User, record.user_id)
    if not user or not user.is_active or user.status != "Active":
        raise TokenError("This account is no longer active.")
    if user.organisation and not user.organisation.is_active:
        raise TokenError("This organisation's workspace is suspended.")

    # Commit the revocation before issuing, so one refresh token can never be exchanged twice.
    record.revoked_at = naive_utcnow()
    db.session.commit()
    tokens = _issue_tokens(user)
    return {"user": user.to_dict(), **tokens}


def current_principal():
    """Resolve the caller from the access token's subject, then re-read the user
    row. Role and organisation always come from the database, never the token."""
    from flask_jwt_extended import get_jwt, get_jwt_identity

    from app.core.errors import AuthenticationError
    from app.core.permissions import Principal
    from app.services.session_guard import enforce_session_rules

    identity = str(get_jwt_identity() or "")
    # Subjects are our own numeric user ids; anything else (or an id too large for the
    # database integer column) is treated as an invalid session, not a server error.
    valid = identity.isdigit() and int(identity) <= 2_147_483_647
    user = db.session.get(User, int(identity)) if valid else None
    if user is None:
        raise AuthenticationError("Your session is no longer valid. Please sign in again.")
    if not user.is_active or user.status != "Active":
        raise AuthenticationError("This account has been deactivated.")
    if user.organisation_id:
        organisation = db.session.get(Organisation, user.organisation_id)
        if organisation is None or organisation.status == "Suspended":
            raise AuthenticationError("This workspace is suspended. Contact your administrator.")
    enforce_session_rules(user, get_jwt(), request.endpoint)
    employee = db.session.get(Employee, user.employee_id) if user.employee_id else None
    # A login is only ever linked to an employee of its own tenant; ignore any other link.
    if employee is not None and (employee.deleted_at is not None
                                 or employee.organisation_id != user.organisation_id):
        employee = None
    return Principal(user=user, employee=employee)
