"""Sign-in, token refresh and sign-out."""

from flask import jsonify
from flask_jwt_extended import verify_jwt_in_request

from app.routes.common import body
from app.schemas.auth import LoginSchema
from app.schemas.base import load_or_raise
from app.services import auth_service
from app.services.refresh_cookie import clear_refresh_cookie, read_refresh_cookie, require_csrf_header, token_response
from .blueprint import bp


def _bearer_jti_and_exp():
    """Read the token claims if a valid access token was sent, otherwise None."""
    try:
        verify_jwt_in_request(optional=True)
        from flask_jwt_extended import get_jwt

        claims = get_jwt() or {}
        return claims.get("jti"), claims.get("exp")
    except Exception:  # noqa: BLE001 - logout must never fail on a stale token
        return None, None


@bp.post("/login")
def login():
    payload = load_or_raise(LoginSchema(), body())
    return token_response(auth_service.login(payload))


@bp.post("/refresh")
def refresh():
    # The refresh token is read only from the httpOnly cookie, never the body.
    require_csrf_header()
    return token_response(auth_service.refresh(read_refresh_cookie()))


@bp.post("/logout")
def logout():
    require_csrf_header()
    jti, exp = _bearer_jti_and_exp()
    result = auth_service.logout(jti, exp, read_refresh_cookie())
    return clear_refresh_cookie(jsonify(result))
