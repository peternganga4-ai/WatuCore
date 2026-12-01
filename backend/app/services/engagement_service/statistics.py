"""Engagement totals for announcement managers."""

from sqlalchemy import func

from app.core.errors import PermissionError_
from app.extensions import db
from app.models import AnnouncementComment, AnnouncementReceipt
from .access import is_manager, readable_announcement
from .reactions import reaction_summary
from .receipts import acknowledgement_report


def engagement_statistics(principal, announcement_id: int) -> dict:
    if not is_manager(principal):
        raise PermissionError_("Only announcement managers can see engagement statistics.")
    announcement = readable_announcement(principal, announcement_id)
    comments = dict(db.session.query(AnnouncementComment.visibility,
                                     func.count(AnnouncementComment.id))
                    .filter_by(announcement_id=announcement.id)
                    .group_by(AnnouncementComment.visibility).all())
    reads = db.session.query(func.count(AnnouncementReceipt.id)).filter(
        AnnouncementReceipt.announcement_id == announcement.id,
        AnnouncementReceipt.read_at.isnot(None)).scalar()
    recipients = acknowledgement_report(principal, announcement.id)
    return {"reactions": reaction_summary(announcement.id, principal.id)["counts"],
            "publicComments": comments.get("public", 0),
            "privateReplies": comments.get("private", 0),
            "reads": reads, "audience": len(recipients),
            "acknowledged": sum(1 for row in recipients if row["acknowledgedAt"]),
            "requiresAcknowledgement": announcement.requires_acknowledgement,
            "interactionsEnabled": announcement.interactions_enabled}
