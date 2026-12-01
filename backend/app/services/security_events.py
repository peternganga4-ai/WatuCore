"""Security event recording: an audit-log row plus a privacy-safe log line.

Never pass passwords, tokens, cookies, verification links or secrets here.
The log line carries only the action and the numeric user id, so operations
logs hold no email addresses, names, salaries or other personal data. The
audit row (visible to the tenant's admins) names the account as usual.
"""

from flask import current_app

from app.extensions import db
from app.services.audit_service import audit

# Emails are unique across the whole platform, so staff in one tenant could otherwise
# learn that an address has an account in another tenant. Same wording either way.
EMAIL_UNAVAILABLE = "This email address can't be used for a new account. Use a different address."


def record_security_event(action: str, user, summary: str) -> None:
    """Add the audit row to the current transaction; the caller commits."""
    audit(action, actor=user, resource_type="user", resource_id=user.id,
          summary=summary, organisation_id=user.organisation_id, status="security")
    current_app.logger.warning("security_event action=%s user_id=%s", action, user.id)


def note_unavailable_email(principal) -> None:
    """Audit (and commit, as the caller then raises) a refused address, without the
    address itself, so repeated probing for other tenants' users is visible."""
    audit("user.email_unavailable", actor=principal.user, resource_type="user",
          summary="A new account was refused because the email address is unavailable",
          organisation_id=principal.organisation_id, status="security")
    db.session.commit()
