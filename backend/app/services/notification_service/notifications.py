"""The signed-in user's own inbox: list, unread count, read, dismiss.

Every query filters by both the user and their organisation, so a user can
only ever see or change their own notifications inside their own tenant.
"""

from sqlalchemy import func

from app.core.errors import NotFoundError
from app.extensions import db
from app.models import Notification
from app.utils.dates import naive_utcnow


def _own(user):
    return db.session.query(Notification).filter(
        Notification.organisation_id == user.organisation_id,
        Notification.user_id == user.id)


def unread_count(user) -> int:
    """Counted in the database, so it is exact however many items the UI lists."""
    return _own(user).filter(Notification.is_read.is_(False)).with_entities(
        func.count(Notification.id)).scalar() or 0


def list_notifications(user, *, unread_only=False, limit=50) -> dict:
    query = _own(user)
    if unread_only:
        query = query.filter(Notification.is_read.is_(False))
    rows = query.order_by(Notification.created_at.desc(), Notification.id.desc()).limit(limit).all()
    return {"items": [n.to_dict() for n in rows], "unread": unread_count(user)}


def _find_own(user, notification_id: int) -> Notification:
    notification = _own(user).filter(Notification.id == notification_id).one_or_none()
    if not notification:
        raise NotFoundError("That notification could not be found.")
    return notification


def mark_read(user, notification_id: int) -> dict:
    notification = _find_own(user, notification_id)
    if not notification.is_read:
        notification.is_read = True
        notification.read_at = naive_utcnow()
    db.session.commit()
    return notification.to_dict()


def mark_all_read(user) -> dict:
    changed = _own(user).filter(Notification.is_read.is_(False)).update(
        {"is_read": True, "read_at": naive_utcnow()}, synchronize_session=False)
    db.session.commit()
    return {"message": f"{changed} notification(s) marked as read.", "count": changed}


def dismiss(user, notification_id: int) -> dict:
    """Delete one of the user's own notifications (read or not)."""
    notification = _find_own(user, notification_id)
    db.session.delete(notification)
    db.session.commit()
    return {"id": notification_id, "dismissed": True}


def clear_read(user) -> dict:
    changed = _own(user).filter(Notification.is_read.is_(True)).delete(synchronize_session=False)
    db.session.commit()
    return {"message": f"{changed} notification(s) removed.", "count": changed}
