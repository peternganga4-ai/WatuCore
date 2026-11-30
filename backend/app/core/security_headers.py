"""Baseline HTTP security headers for every API response.

A Content-Security-Policy is intentionally not set here yet: it belongs on the
frontend host and needs testing with fonts and the print view first.
"""

from flask import request

BASELINE_HEADERS = {
    # Browsers must not guess content types (stops an upload or JSON body from
    # being treated as HTML or script).
    "X-Content-Type-Options": "nosniff",
    # The API is never meant to be framed; blocks clickjacking of any HTML reply.
    "X-Frame-Options": "DENY",
    # Never leak URLs (which may contain tokens or ids) to other sites.
    "Referrer-Policy": "no-referrer",
}


def _is_sensitive(path: str) -> bool:
    # Authenticated replies carry salaries, personal data and tokens; auth
    # endpoints return tokens even before a session exists.
    return bool(request.headers.get("Authorization")) or path.startswith("/api/v1/auth/")


def register_security_headers(app) -> None:
    """Attach the baseline headers, and stop caching of sensitive responses."""

    @app.after_request
    def add_security_headers(response):
        for name, value in BASELINE_HEADERS.items():
            response.headers.setdefault(name, value)
        if _is_sensitive(request.path):
            # Shared or browser caches must never keep payroll or personal data.
            response.headers["Cache-Control"] = "no-store"
            response.headers["Pragma"] = "no-cache"
        return response
