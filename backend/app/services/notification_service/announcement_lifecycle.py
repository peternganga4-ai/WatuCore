"""Publishing a draft and editing an announcement (managers only; routes enforce
ANNOUNCEMENT_MANAGE).

Publishing notifies the audience once; a published announcement cannot be
published again. Edits never notify anyone: publication is the single notification point, so a
content fix or audience correction cannot send a second notification. Audience
and expiry are re-validated exactly as on creation; the lifecycle state
(draft/published) is changed only by publish_announcement.
"""

from datetime import date

from app.core.errors import ConflictError, ValidationError
from app.extensions import db
from app.services.audit_service import audit
from .announcement_targets import validated_audience, validated_expiry
from .announcements import _deliver, tenant_announcement

EDITABLE = ("title", "body", "category", "pinned", "interactions_enabled",
            "requires_acknowledgement")


def update_announcement(principal, announcement_id: int, payload: dict) -> dict:
    announcement = tenant_announcement(principal, announcement_id)
    if "audience" in payload or "audience_ref" in payload:
        audience = payload.get("audience", announcement.audience)
        ref = payload["audience_ref"] if "audience_ref" in payload else announcement.audience_ref
        announcement.audience, announcement.audience_ref = validated_audience(
            principal.organisation_id, audience, ref)
    if "expires_on" in payload:
        announcement.expires_on = validated_expiry(payload["expires_on"])
    for key in EDITABLE:
        # None means "unchanged": an edit can change these fields but not blank them.
        if payload.get(key) is not None:
            setattr(announcement, key, payload[key].strip() if key == "title" else payload[key])
    audit("announcement.updated", actor=principal.user, resource_type="announcement",
          resource_id=announcement.id, summary=f"Announcement '{announcement.title}' updated",
          organisation_id=principal.organisation_id)
    db.session.commit()
    return announcement.to_dict()


def publish_announcement(principal, announcement_id: int) -> dict:
    """Publish a draft now. Re-publishing is refused, so nobody is notified twice."""
    announcement = tenant_announcement(principal, announcement_id)
    if announcement.is_published:
        raise ConflictError("This announcement is already published.")
    # Re-checked at publish time: the target department or role may have changed since drafting.
    validated_audience(principal.organisation_id, announcement.audience, announcement.audience_ref)
    if announcement.expires_on and announcement.expires_on < date.today():
        raise ValidationError({"expiresOn": ["This draft has expired; change its expiry first."]})
    announcement.is_published, announcement.published_on = True, date.today()
    _deliver(principal, announcement)
    audit("announcement.published", actor=principal.user, resource_type="announcement",
          resource_id=announcement.id, summary=f"Announcement '{announcement.title}' published",
          organisation_id=principal.organisation_id)
    db.session.commit()
    return announcement.to_dict()
