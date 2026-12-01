"""Who reacted to an announcement, for the "who reacted" popup.

Rules:
- Anyone who may read the announcement may see who reacted; anything else is a 404
  (same rule as the reaction counts, so other tenants learn nothing).
- Only what the popup renders is returned: display name, reaction, time and whether
  it is the caller. Never emails, phone numbers or employee numbers.
- A photo reference is returned only when the caller could already open that
  employee's photo under the employee-record scoping rules. Otherwise the UI shows
  initials, so this list never widens who can see whose photo.
- reactedAt is the row's created_at, set by the database in UTC. Changing or
  re-adding a reaction inserts a new row, so the time is when it was chosen.
"""

from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from app.extensions import db
from app.models import AnnouncementReaction, Employee, Organisation, User
from app.models.communications import ANNOUNCEMENT_REACTIONS
from app.services.employee_service.scoping import scope_query
from app.utils.dates import iso
from .access import readable_announcement

DEFAULT_TIMEZONE = "Africa/Nairobi"


def company_timezone(organisation) -> str:
    """The company's IANA time zone for display, or Africa/Nairobi when unset or invalid."""
    name = organisation.setting("timezone_name") if organisation is not None else None
    try:
        ZoneInfo(name)
    except (ZoneInfoNotFoundError, TypeError, ValueError):
        return DEFAULT_TIMEZONE
    return name


def _photo_visible(principal, employee_ids: list[int]) -> set[int]:
    """One query: which of these employees' photos the caller may already open."""
    if not employee_ids:
        return set()
    query = scope_query(principal, db.session.query(Employee.id))
    return {row[0] for row in query.filter(Employee.id.in_(employee_ids))}


def reaction_details(principal, announcement_id: int) -> dict:
    announcement = readable_announcement(principal, announcement_id)
    # A single joined query for every reactor (no per-person lookups).
    rows = (db.session.query(AnnouncementReaction.id, AnnouncementReaction.reaction,
                             AnnouncementReaction.created_at, User.id, User.name,
                             Employee.id, Employee.photo_storage_key)
            .join(User, User.id == AnnouncementReaction.user_id)
            .outerjoin(Employee, Employee.id == User.employee_id)
            .filter(AnnouncementReaction.announcement_id == announcement.id,
                    AnnouncementReaction.organisation_id == principal.organisation_id)
            .order_by(AnnouncementReaction.created_at.desc(), AnnouncementReaction.id.desc())
            .all())
    with_photo = [row[5] for row in rows if row[5] is not None and row[6]]
    visible = _photo_visible(principal, with_photo)
    reactors = [{"id": reaction_id, "name": name or "Team member", "reaction": reaction,
                 "reactedAt": iso(created_at), "isMe": user_id == principal.id,
                 "photoEmployeeId": employee_id if employee_id in visible else None}
                for reaction_id, reaction, created_at, user_id, name, employee_id, _ in rows]
    counts = {name: 0 for name in ANNOUNCEMENT_REACTIONS}
    for person in reactors:
        counts[person["reaction"]] = counts.get(person["reaction"], 0) + 1
    mine = next((person["reaction"] for person in reactors if person["isMe"]), None)
    organisation = db.session.get(Organisation, principal.organisation_id)
    return {"timezone": company_timezone(organisation), "total": len(reactors),
            "counts": counts, "mine": mine, "reactors": reactors}
