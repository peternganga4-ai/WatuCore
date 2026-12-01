"""Creating in-app notifications, honouring each user's in-app preferences.

Rules:
- A user without a preference row gets every notification (all categories
  default to on), matching what the settings page shows for a new account.
- `in_app_enabled = False` or `categories["inApp"][<category>] = False` silences
  that category for that user only.
- Security notifications (kind "security") are never silenced: a user must
  always learn about events on their own account.
- Nothing here commits. Notifications join the caller's transaction, so if the
  business action rolls back its notifications roll back with it.
"""

from app.extensions import db
from app.models import Notification, NotificationPreference

# Preference category for each notification kind (keys match the settings page).
CATEGORY_BY_KIND = {
    "leave": "leave", "approval": "leave", "payroll": "payroll",
    "performance": "performance", "announcement": "announcements",
}
ALWAYS_DELIVERED_KINDS = {"security"}


def wants_in_app(user_id: int, organisation_id: int, category: str) -> bool:
    pref = db.session.query(NotificationPreference).filter_by(
        user_id=user_id, organisation_id=organisation_id).one_or_none()
    if pref is None:
        return True
    if pref.in_app_enabled is False:
        return False
    in_app = (pref.categories or {}).get("inApp") or {}
    return in_app.get(category, True) is not False


def notify(user_id: int, organisation_id: int, title: str, body: str, *,
           kind="info", link=None, actor_name=None, category=None) -> Notification | None:
    """Queue one in-app notification in the current transaction.

    Returns None when the recipient has switched this category off. Never sends
    email or SMS; external delivery is a separate integration concern.
    """
    if kind not in ALWAYS_DELIVERED_KINDS:
        category = category or CATEGORY_BY_KIND.get(kind, "system")
        if not wants_in_app(user_id, organisation_id, category):
            return None
    notification = Notification(
        organisation_id=organisation_id, user_id=user_id, title=title, body=body,
        kind=kind, link=link, actor_name=actor_name, is_read=False)
    db.session.add(notification)
    return notification


def notify_users(users, organisation_id: int, title: str, body: str, *,
                 kind="info", link=None, exclude_user_ids=()) -> int:
    """Notify each distinct user once, skipping excluded ids (e.g. the actor)."""
    sent, seen = 0, set(exclude_user_ids)
    for user in users:
        if user.id in seen:
            continue
        seen.add(user.id)
        if notify(user.id, organisation_id, title, body, kind=kind, link=link):
            sent += 1
    return sent
