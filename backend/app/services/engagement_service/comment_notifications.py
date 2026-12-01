"""Who is told about a new announcement comment.

- A reply notifies the thread starter (unless they wrote it).
- A new private thread notifies the announcement's author, or the tenant's
  announcement managers when the author has no active account.
- A reply inside a private thread by its starter notifies the author likewise.
Bodies are never copied into notifications; private text stays in its thread.
"""

from app.core.permissions import Permission
from app.extensions import db
from app.models import User
from app.services.notification_service import notify_users, users_with

LINK = "/app/announcements"


def _author_or_managers(announcement) -> list[User]:
    author = db.session.get(User, announcement.author_id) if announcement.author_id else None
    if author is not None and author.is_active and author.organisation_id == \
            announcement.organisation_id:
        return [author]
    return users_with(announcement.organisation_id, Permission.ANNOUNCEMENT_MANAGE)


def comment_added(announcement, comment, root, actor) -> int:
    private = comment.visibility == "private"
    if root is not None and root.author_id != actor.id:
        recipients = [user for user in [db.session.get(User, root.author_id)] if user]
        title = "New private reply" if private else "New reply to your comment"
    elif private:
        recipients = _author_or_managers(announcement)
        title = "New private reply to your announcement"
    else:
        return 0
    return notify_users(recipients, announcement.organisation_id, title,
                        f"{actor.name} replied on \"{announcement.title}\".",
                        kind="announcement", link=LINK, exclude_user_ids=(actor.id,))
