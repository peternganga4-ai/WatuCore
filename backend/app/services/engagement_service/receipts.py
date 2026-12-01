"""Read and acknowledgement receipts, and the managers' acknowledgement report."""

from app.core.errors import PermissionError_, ValidationError
from app.extensions import db
from app.models import AnnouncementReceipt
from app.services.audit_service import audit
from app.services.notification_service import active_tenant_users, principal_for
from app.services.notification_service.audience import reaches
from app.utils.dates import iso, naive_utcnow
from .access import is_manager, readable_announcement


def _receipt(announcement, user_id: int) -> AnnouncementReceipt:
    receipt = db.session.query(AnnouncementReceipt).filter_by(
        announcement_id=announcement.id, user_id=user_id).one_or_none()
    if receipt is None:
        receipt = AnnouncementReceipt(organisation_id=announcement.organisation_id,
                                      announcement_id=announcement.id, user_id=user_id)
        db.session.add(receipt)
    return receipt


def mark_read(principal, announcement_id: int) -> dict:
    announcement = readable_announcement(principal, announcement_id)
    receipt = _receipt(announcement, principal.id)
    # Keep the first read time; reopening the announcement does not move it.
    receipt.read_at = receipt.read_at or naive_utcnow()
    db.session.commit()
    return {"readAt": iso(receipt.read_at), "acknowledgedAt": iso(receipt.acknowledged_at)}


def acknowledge(principal, announcement_id: int) -> dict:
    """Record that the caller acknowledged it; the first acknowledgement is final."""
    announcement = readable_announcement(principal, announcement_id)
    if not announcement.requires_acknowledgement:
        raise ValidationError(message="This announcement does not ask for acknowledgement.")
    receipt = _receipt(announcement, principal.id)
    if receipt.acknowledged_at is None:
        receipt.read_at = receipt.read_at or naive_utcnow()
        receipt.acknowledged_at = naive_utcnow()
        audit("announcement.acknowledged", actor=principal.user, resource_type="announcement",
              resource_id=announcement.id, organisation_id=principal.organisation_id,
              summary=f"{principal.user.name} acknowledged announcement #{announcement.id}")
    db.session.commit()
    return {"readAt": iso(receipt.read_at), "acknowledgedAt": iso(receipt.acknowledged_at)}


def acknowledgement_report(principal, announcement_id: int) -> list[dict]:
    """Every current recipient with their read/acknowledged times (managers only)."""
    if not is_manager(principal):
        raise PermissionError_("Only announcement managers can see who has acknowledged.")
    announcement = readable_announcement(principal, announcement_id)
    receipts = {row.user_id: row for row in db.session.query(AnnouncementReceipt).filter_by(
        announcement_id=announcement.id)}
    rows = []
    for user in active_tenant_users(principal.organisation_id):
        # Built from the current audience, so the report always matches who should acknowledge.
        if not reaches(announcement, principal_for(user)):
            continue
        receipt = receipts.get(user.id)
        rows.append({"userRef": user.id, "name": user.name,
                     "readAt": iso(receipt.read_at) if receipt else None,
                     "acknowledgedAt": iso(receipt.acknowledged_at) if receipt else None})
    return rows
