"""Company announcements: listing (audience-filtered), drafting, publishing, deleting.

Lifecycle: Draft -> Published (explicit publish action, once) -> Expired (after
`expires_on`). Notifications are sent only when an announcement becomes
published and live, never for drafts or edits, so each recipient is told once.
Publishing a draft and editing live in announcement_lifecycle.py.
"""

from datetime import date

from app.core.errors import NotFoundError
from app.core.permissions import Permission
from app.extensions import db
from app.models import Announcement
from app.services.audit_service import audit
from .announcement_targets import validated_audience, validated_expiry
from .audience import is_live, reaches, visible_to
from .delivery import notify_users
from .recipients import active_tenant_users, principal_for


def list_announcements(principal, limit=50) -> list[dict]:
    """Announcements for this principal: all of them for managers, otherwise only
    live announcements addressed to them (see audience.py)."""
    query = db.session.query(Announcement).filter(
        Announcement.organisation_id == principal.organisation_id)
    if not principal.has(Permission.ANNOUNCEMENT_MANAGE):
        query = visible_to(query, principal)
    rows = (query.order_by(Announcement.pinned.desc(), Announcement.published_on.desc())
            .limit(limit).all())
    return [a.to_dict() for a in rows]


def tenant_announcement(principal, announcement_id: int) -> Announcement:
    announcement = db.session.query(Announcement).filter_by(
        id=announcement_id, organisation_id=principal.organisation_id).one_or_none()
    if not announcement:
        raise NotFoundError("That announcement could not be found.")
    return announcement


def _deliver(principal, announcement) -> int:
    # Notify exactly the audience that may read it, and only once it is live.
    if not is_live(announcement):
        return 0
    recipients = [user for user in active_tenant_users(principal.organisation_id)
                  if reaches(announcement, principal_for(user))]
    return notify_users(recipients, principal.organisation_id, announcement.title,
                        announcement.body[:280], kind="announcement", link="/announcements",
                        exclude_user_ids=(principal.id,))


def create_announcement(principal, payload: dict) -> dict:
    audience, ref = validated_audience(principal.organisation_id, payload.get("audience", "all"),
                                       payload.get("audience_ref"))
    publish = payload.get("publish", payload.get("is_published", True))
    announcement = Announcement(
        organisation_id=principal.organisation_id, title=payload["title"].strip(),
        body=payload["body"], category=payload.get("category", "General"),
        pinned=bool(payload.get("pinned")), audience=audience, audience_ref=ref,
        published_on=date.today(), expires_on=validated_expiry(payload.get("expires_on")),
        is_published=bool(publish), author_id=principal.id, author_name=principal.user.name,
        views=0, interactions_enabled=payload.get("interactions_enabled", True),
        requires_acknowledgement=payload.get("requires_acknowledgement", False))
    db.session.add(announcement)
    db.session.flush()
    _deliver(principal, announcement)
    state = "published" if announcement.is_published else "drafted"
    audit(f"announcement.{state}", actor=principal.user, resource_type="announcement",
          resource_id=announcement.id, summary=f"Announcement '{announcement.title}' {state}",
          organisation_id=principal.organisation_id)
    db.session.commit()
    return announcement.to_dict()


def delete_announcement(principal, announcement_id: int) -> dict:
    announcement = tenant_announcement(principal, announcement_id)
    audit("announcement.deleted", actor=principal.user, resource_type="announcement",
          resource_id=announcement.id, summary=f"Announcement '{announcement.title}' deleted",
          organisation_id=principal.organisation_id)
    db.session.delete(announcement)
    db.session.commit()
    return {"message": "Announcement deleted."}
