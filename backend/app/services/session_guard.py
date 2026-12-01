"""Access-token claims and the rules applied to every authenticated request."""

from datetime import timezone

from app.core.errors import AuthenticationError, PermissionError_

# While a temporary (admin-set) password is active, only these endpoints work:
# enough to see who you are, change the password, or sign out.
PASSWORD_CHANGE_ENDPOINTS = frozenset({
    "auth.me", "auth.permissions", "auth.change_password", "auth.logout",
})

PASSWORD_CHANGE_REQUIRED = "Change your temporary password before continuing."


def password_stamp(user) -> str:
    """Identifies the user's current password; it changes whenever the password does."""
    changed = user.password_changed_at
    if changed is None:
        return ""
    if changed.tzinfo is not None:  # PostgreSQL returns aware values, SQLite naive UTC
        changed = changed.astimezone(timezone.utc).replace(tzinfo=None)
    return changed.isoformat()


def token_claims(user) -> dict:
    """Extra claims for every access token. Role and organisation are informative
    only: authorisation always re-reads them from the database."""
    return {
        "role": user.role,
        "org": user.organisation_id,
        "ver": int(user.updated_at.timestamp()) if user.updated_at else 0,
        "pwd": password_stamp(user),
    }

    
def enforce_session_rules(user, claims: dict, endpoint: str | None) -> None:
    """Reject stale sessions and enforce a pending forced password change.

    Enforced on the server for every request, so neither direct API calls nor
    frontend navigation can get around them.
    """
    # A password change (by the user or an admin reset) ends every session that
    # started before it, including the one that made the change. Exact match,
    # so a token minted a moment before the change can never slip through.
    if claims.get("pwd", "") != password_stamp(user):
        raise AuthenticationError("Your password was changed. Please sign in again.")

    if user.must_change_password and endpoint not in PASSWORD_CHANGE_ENDPOINTS:
        raise PermissionError_(PASSWORD_CHANGE_REQUIRED)
