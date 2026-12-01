"""Which announcement a caller may engage with, and who manages its replies.

Rules:
- Engagement requires being able to read the announcement: managers
  (ANNOUNCEMENT_MANAGE) reach any announcement in their tenant; everyone else
  only live announcements addressed to them. Anything else is a 404.
- When a manager switches interactions off, nobody can add comments or
  reactions; existing ones stay readable.
- A private thread is visible to the employee who started it, the
  announcement's author and announcement managers, and to nobody else.
"""

from app.core.errors import ConflictError, NotFoundError
from app.core.permissions import Permission
from app.services.notification_service.announcements import tenant_announcement
from app.services.notification_service.audience import is_live, reaches

MISSING = "That announcement could not be found."


def is_manager(principal) -> bool:
    return principal.has(Permission.ANNOUNCEMENT_MANAGE)


def readable_announcement(principal, announcement_id: int):
    announcement = tenant_announcement(principal, announcement_id)
    if is_manager(principal):
        return announcement
    if not (is_live(announcement) and reaches(announcement, principal)):
        raise NotFoundError(MISSING)
    return announcement


def interactive_announcement(principal, announcement_id: int):
    announcement = readable_announcement(principal, announcement_id)
    if not announcement.interactions_enabled:
        raise ConflictError("Comments and reactions are switched off for this announcement.")
    return announcement


def manages_private_replies(principal, announcement) -> bool:
    return is_manager(principal) or announcement.author_id == principal.id
