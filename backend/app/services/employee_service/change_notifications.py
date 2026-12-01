"""Notifications for employee change requests (field names only, never values)."""

from app.core.permissions import Permission
from app.services.notification_service import employee_users, notify_users, users_with

LINK = "/app/profile"
REVIEW_LINK = "/app/requests"


def change_requested(request, employee, actor) -> int:
    reviewers = [user for user in users_with(request.organisation_id, Permission.EMPLOYEE_UPDATE)
                 if user.employee_id != employee.id]
    return notify_users(reviewers, request.organisation_id, "Profile change requested",
                        f"{employee.full_name} asked HR to update their record.",
                        kind="approval", link=REVIEW_LINK, exclude_user_ids=(actor.id,))


def change_decided(request, actor) -> int:
    return notify_users(employee_users(request.organisation_id, request.employee_id),
                        request.organisation_id, f"Profile change {request.status.lower()}",
                        f"HR {request.status.lower()} your requested change.",
                        kind="approval", link=LINK, exclude_user_ids=(actor.id,))
