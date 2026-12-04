"""Demo Mode request guard: refuses writes outside policy.ALLOWED_WRITES.

It runs before every request, ahead of authentication, and only ever refuses: an
allowed request continues to the view and its normal permission and tenant checks.
Off unless DEMO_MODE is true; the setting is read on each request.
"""

from http import HTTPStatus

from flask import current_app, request

from app.core.errors import ApiError
from .policy import ALLOWED_WRITES, SAFE_METHODS

DEMO_READ_ONLY_CODE = "demo_read_only"


class DemoReadOnlyError(ApiError):
    """403 with a stable `code` so the frontend can explain the demo restriction."""

    status_code = HTTPStatus.FORBIDDEN
    default_message = "This action is disabled in the public demo."

    def to_dict(self) -> dict:
        return {**super().to_dict(), "code": DEMO_READ_ONLY_CODE}


def is_allowed(method: str, endpoint: str | None, matched: bool) -> bool:
    """Safe methods pass. Unmatched requests pass: no view runs and Flask answers
    404/405 (or redirects to a URL that is checked again). Writes need the allowlist."""
    if method in SAFE_METHODS or not matched:
        return True
    return (method, endpoint) in ALLOWED_WRITES


def enforce_demo_mode():
    if not current_app.config["DEMO_MODE"]:
        return None
    if not is_allowed(request.method, request.endpoint, request.url_rule is not None):
        raise DemoReadOnlyError()
    return None


def register_demo_guard(app) -> None:
    app.before_request(enforce_demo_mode)
