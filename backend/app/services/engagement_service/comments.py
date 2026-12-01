"""Public comments and private replies on announcements.

Private replies are fetched only by `private_threads`, which applies the
private-thread rule from access.py; `public_comments` filters on
visibility == "public" in SQL, so no public endpoint can return a private reply.
Replies always join the thread's first comment and keep its visibility.
"""

from app.core.errors import NotFoundError, PermissionError_
from app.extensions import db
from app.models import AnnouncementComment
from app.services.audit_service import audit
from .access import (interactive_announcement, is_manager, manages_private_replies,
                     readable_announcement)
from .comment_notifications import comment_added


def _thread_root(announcement, parent_id):
    if not parent_id:
        return None
    parent = db.session.query(AnnouncementComment).filter_by(
        id=parent_id, announcement_id=announcement.id).one_or_none()
    if parent is None:
        raise NotFoundError("That comment could not be found.")
    # Threads are one level deep: a reply to a reply joins the original thread.
    if parent.parent_id is None:
        return parent
    return db.session.get(AnnouncementComment, parent.parent_id)


def _may_join_private(principal, announcement, root) -> bool:
    return root.author_id == principal.id or manages_private_replies(principal, announcement)


def add_comment(principal, announcement_id: int, payload: dict) -> dict:
    announcement = interactive_announcement(principal, announcement_id)
    root = _thread_root(announcement, payload.get("parent_id"))
    # A reply inherits its thread's visibility, so a private thread can never turn public.
    visibility = root.visibility if root else payload["visibility"]
    if visibility == "private" and root and not _may_join_private(principal, announcement, root):
        # Same answer as a missing comment: a private thread's existence never leaks.
        raise NotFoundError("That comment could not be found.")
    comment = AnnouncementComment(
        organisation_id=announcement.organisation_id, announcement_id=announcement.id,
        author_id=principal.id, author_name=principal.user.name,
        parent_id=root.id if root else None, visibility=visibility,
        body=payload["body"].strip())
    db.session.add(comment)
    db.session.flush()
    comment_added(announcement, comment, root, principal.user)
    db.session.commit()
    return comment.to_dict(moderator=is_manager(principal))


def public_comments(principal, announcement_id: int) -> list[dict]:
    announcement = readable_announcement(principal, announcement_id)
    rows = db.session.query(AnnouncementComment).filter(
        AnnouncementComment.announcement_id == announcement.id,
        AnnouncementComment.visibility == "public").order_by(AnnouncementComment.id)
    moderator = is_manager(principal)
    return [row.to_dict(moderator=moderator) for row in rows]


def private_threads(principal, announcement_id: int) -> list[dict]:
    """Managers and the author see every private thread; others only their own."""
    announcement = readable_announcement(principal, announcement_id)
    rows = db.session.query(AnnouncementComment).filter(
        AnnouncementComment.announcement_id == announcement.id,
        AnnouncementComment.visibility == "private").order_by(AnnouncementComment.id).all()
    if not manages_private_replies(principal, announcement):
        own_roots = {row.id for row in rows if row.parent_id is None
                     and row.author_id == principal.id}
        # Others get only threads they started, with every reply in them.
        rows = [row for row in rows if (row.parent_id or row.id) in own_roots]
    moderator = is_manager(principal)
    return [row.to_dict(moderator=moderator) for row in rows]


def moderate_comment(principal, comment_id: int, hidden: bool) -> dict:
    if not is_manager(principal):
        raise PermissionError_("Only announcement managers can moderate comments.")
    comment = db.session.query(AnnouncementComment).filter_by(
        id=comment_id, organisation_id=principal.organisation_id).one_or_none()
    if comment is None:
        raise NotFoundError("That comment could not be found.")
    from app.utils.dates import naive_utcnow

    # Hiding is reversible and keeps the text for moderators; nothing is deleted.
    comment.hidden_at = naive_utcnow() if hidden else None
    comment.hidden_by_id = principal.id if hidden else None
    audit("announcement.comment_" + ("hidden" if hidden else "restored"), actor=principal.user,
          resource_type="announcement_comment", resource_id=comment.id,
          summary=f"Comment #{comment.id} {'hidden' if hidden else 'restored'}",
          organisation_id=principal.organisation_id)
    db.session.commit()
    return comment.to_dict(moderator=True)
