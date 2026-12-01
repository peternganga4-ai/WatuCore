"""In-app notifications for the leave workflow.

Rules:
- Applied: everyone who may decide the request is told (same rule as the
  decision itself, `leave_approval.can_decide`), so department managers only
  hear about their own department or direct reports. The requester and the
  person who filed it are never asked to approve it.
- Approved / rejected: the employee's own login(s) are told the outcome.
- Cancelled by the requester: the approvers are told. Cancelled by an
  approver: the employee is told. The person who cancelled is never notified.
- Privacy: messages carry only the leave type, dates and day count. The
  reason, handover notes and decision comment are never copied, because they
  can contain medical or personal details.
- Called inside the business transaction and never commits, so a rolled-back
  action leaves no notifications behind.
"""

from app.extensions import db
from app.services.notification_service import employee_users, leave_approvers, notify_users

LINK = "/app/leave"


def _summary(request) -> str:
    period = request.start_date.isoformat()
    if request.end_date != request.start_date:
        period += f" to {request.end_date.isoformat()}"
    kind = request.leave_type.name if request.leave_type else "Leave"
    return f"{kind} leave, {period} ({float(request.days):g} day(s))"


def _employee_name(request) -> str:
    return request.employee.full_name if request.employee else "An employee"


def _to_approvers(request, title: str, body: str, actor_id: int) -> int:
    return notify_users(leave_approvers(request), request.organisation_id, title, body,
                        kind="leave", link=LINK, exclude_user_ids=(actor_id,))


def _to_employee(request, title: str, body: str, actor_id: int) -> int:
    users = employee_users(request.organisation_id, request.employee_id)
    return notify_users(users, request.organisation_id, title, body,
                        kind="leave", link=LINK, exclude_user_ids=(actor_id,))


def leave_applied(request, actor) -> int:
    db.session.flush()  # the new request needs its id and relationships
    body = f"{_employee_name(request)} requested {_summary(request)}."
    return _to_approvers(request, "Leave request awaiting your decision", body, actor.id)


def leave_decided(request, actor) -> int:
    outcome = request.status.lower()  # "approved" or "rejected"
    body = f"Your {_summary(request)} was {outcome}."
    return _to_employee(request, f"Leave request {outcome}", body, actor.id)


def leave_cancelled(request, actor, by: str) -> int:
    if by == "requester":
        body = f"{_employee_name(request)} cancelled {_summary(request)}."
        return _to_approvers(request, "Leave request cancelled", body, actor.id)
    body = f"Your {_summary(request)} was cancelled by an approver."
    return _to_employee(request, "Your leave was cancelled", body, actor.id)
