"""The refresh token lives only in an httpOnly cookie, never in JavaScript.

Previously the refresh token was returned in JSON and kept in
localStorage, where any XSS could steal a 14-day session. Now:
- login/refresh responses carry it only as an httpOnly cookie;
- the cookie is SameSite=Strict and scoped to /api/v1/auth, so the browser
  sends it only to the auth endpoints of the same site;
- refresh and logout also require the X-Requested-With header, which a
  cross-site form cannot send and other origins cannot add (CORS), as a
  second CSRF defence.
Production requires the same origin for frontend and API (example.com and
example.com/api), which the nginx reference config provides.
"""

from flask import current_app, jsonify, request

from app.core.errors import PermissionError_

COOKIE_NAME = "wc_refresh"
COOKIE_PATH = "/api/v1/auth"
CSRF_HEADER = "X-Requested-With"
CSRF_VALUE = "XMLHttpRequest"


def require_csrf_header() -> None:
    if request.headers.get(CSRF_HEADER) != CSRF_VALUE:
        raise PermissionError_("This request is missing a required security header.")


def read_refresh_cookie() -> str | None:
    return request.cookies.get(COOKIE_NAME) or None


def _cookie_options() -> dict:
    return {"httponly": True, "samesite": "Strict", "path": COOKIE_PATH,
            "secure": bool(current_app.config.get("REFRESH_COOKIE_SECURE", True))}


def token_response(result: dict, status: int = 200):
    """JSON response for login/refresh with the refresh token moved into the cookie."""
    refresh_token = result.pop("refreshToken", None)
    response = jsonify(result)
    response.status_code = status
    if refresh_token:
        lifetime = current_app.config["JWT_REFRESH_TOKEN_EXPIRES"]
        response.set_cookie(COOKIE_NAME, refresh_token,
                            max_age=int(lifetime.total_seconds()), **_cookie_options())
    return response


def clear_refresh_cookie(response):
    response.delete_cookie(COOKIE_NAME, **_cookie_options())
    return response
