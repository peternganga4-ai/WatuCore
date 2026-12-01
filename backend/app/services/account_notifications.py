"""Notifications to a user about changes an administrator made to their own account.

Rules:
- Only the affected user is told, and only while their login is active (an
  inactive or pending account could not read it). Administrators are not named.
- Role changes and administrator password resets use kind "security", which
  preferences can never silence: a user must always learn about changes to
  their own access. Employee link/unlink use kind "account" (the "system"
  preference category).
- No passwords, reset or invitation tokens, or URLs carrying secrets are ever
  included; links point at the user's own profile page.
- Called inside the business transaction before its commit; never commits.
"""

from app.core.permissions import ROLE_LABELS
from app.services.notification_service import notify

PROFILE = "/app/profile"


def _tell(user, title: str, body: str, kind: str) -> bool:
    if not (user.is_active and user.status == "Active" and user.organisation_id):
        return False
    return notify(user.id, user.organisation_id, title, body, kind=kind, link=PROFILE) is not None


def role_changed(user, old_role: str, new_role: str) -> bool:
    if not new_role or new_role == old_role:
        return False  # no-op updates notify nobody
    old, new = ROLE_LABELS.get(old_role, old_role), ROLE_LABELS.get(new_role, new_role)
    return _tell(user, "Your role was changed",
                 f"Your role is now {new} (previously {old}).", "security")


def employee_linked(user) -> bool:
    return _tell(user, "Employee profile linked",
                 "Your account is now linked to your employee profile.", "account")


def employee_unlinked(user) -> bool:
    return _tell(user, "Employee profile unlinked",
                 "Your account is no longer linked to an employee profile. "
                 "Contact HR if this is unexpected.", "account")


def password_reset_by_admin(user) -> bool:
    return _tell(user, "Your password was reset",
                 "An administrator reset your password. You will be asked to choose a new one "
                 "when you next sign in. Contact HR if you did not expect this.", "security")
