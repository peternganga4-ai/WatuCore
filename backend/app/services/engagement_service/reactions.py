"""One reaction per user per announcement."""

from sqlalchemy import func

from app.core.errors import ValidationError
from app.extensions import db
from app.models import AnnouncementReaction
from app.models.communications import ANNOUNCEMENT_REACTIONS
from .access import interactive_announcement, readable_announcement


def reaction_summary(announcement_id: int, user_id: int) -> dict:
    rows = (db.session.query(AnnouncementReaction.reaction, func.count(AnnouncementReaction.id))
            .filter_by(announcement_id=announcement_id)
            .group_by(AnnouncementReaction.reaction).all())
    mine = db.session.query(AnnouncementReaction.reaction).filter_by(
        announcement_id=announcement_id, user_id=user_id).scalar()
    return {"counts": {name: 0 for name in ANNOUNCEMENT_REACTIONS} | dict(rows), "mine": mine}


def get_reactions(principal, announcement_id: int) -> dict:
    announcement = readable_announcement(principal, announcement_id)
    return reaction_summary(announcement.id, principal.id)


def set_reaction(principal, announcement_id: int, reaction: str | None) -> dict:
    """Add or change the caller's reaction; None removes it.

    Sending the same reaction again changes nothing and keeps its original time.
    """
    if reaction is not None and reaction not in ANNOUNCEMENT_REACTIONS:
        raise ValidationError({"reaction": ["Choose a valid reaction."]})
    announcement = interactive_announcement(principal, announcement_id)
    row = db.session.query(AnnouncementReaction).filter_by(
        announcement_id=announcement.id, user_id=principal.id).one_or_none()
    if reaction is None:
        if row is not None:
            db.session.delete(row)
    elif row is None:
        db.session.add(AnnouncementReaction(organisation_id=announcement.organisation_id,
                                            announcement_id=announcement.id,
                                            user_id=principal.id, reaction=reaction))
    elif row.reaction != reaction:
        # A changed reaction is a new reaction: replace the row so its time is now.
        db.session.delete(row)
        db.session.flush()
        db.session.add(AnnouncementReaction(organisation_id=announcement.organisation_id,
                                            announcement_id=announcement.id,
                                            user_id=principal.id, reaction=reaction))
    db.session.commit()
    return reaction_summary(announcement.id, principal.id)
