"""Who may see an announcement.

Rules:
- Only published announcements whose publish date has arrived and which have
  not expired are visible to ordinary recipients.
- "all" reaches everyone in the tenant; "department", "role" and "employee"
  reach only users whose department id, role or employee id equals
  `audience_ref`. A missing or unknown audience/reference reaches nobody:
  malformed data never widens access.
- Announcement managers (HR, company admins) see every announcement in their
  own tenant, including drafts, so they can manage them.
"""

from datetime import date

from sqlalchemy import and_, or_

from app.models import Announcement


def is_live(announcement, today: date | None = None) -> bool:
    today = today or date.today()
    return bool(announcement.is_published and announcement.published_on <= today
                and (announcement.expires_on is None or announcement.expires_on >= today))


def reaches(announcement, principal) -> bool:
    """Whether one live announcement is addressed to this principal."""
    audience, ref = announcement.audience, announcement.audience_ref
    if audience == "all":
        return True
    if not ref:
        return False
    if audience == "department":
        return principal.department_id is not None and ref == str(principal.department_id)
    if audience == "role":
        return ref == principal.role
    if audience == "employee":
        return principal.employee_id is not None and ref == str(principal.employee_id)
    return False


def visible_to(query, principal, today: date | None = None):
    """Restrict an announcement query to what this principal may read (SQL form of the rules)."""
    today = today or date.today()
    targets = [Announcement.audience == "all",
               and_(Announcement.audience == "role", Announcement.audience_ref == principal.role)]
    if principal.department_id is not None:
        targets.append(and_(Announcement.audience == "department",
                            Announcement.audience_ref == str(principal.department_id)))
    if principal.employee_id is not None:
        targets.append(and_(Announcement.audience == "employee",
                            Announcement.audience_ref == str(principal.employee_id)))
    return query.filter(
        Announcement.is_published.is_(True), Announcement.published_on <= today,
        or_(Announcement.expires_on.is_(None), Announcement.expires_on >= today),
        or_(*targets))
