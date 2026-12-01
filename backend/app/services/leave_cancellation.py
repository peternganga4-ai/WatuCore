"""Cancelling leave and restoring the balance it held.

Business rules:
- The requester may cancel a Pending request, or an Approved one before its
  start date. Once leave has started or ended, only an approver who may decide
  it (leave_approval.can_decide: never the employee themselves) can cancel it;
  otherwise employees could erase leave they have already taken.
- Pending days or taken days are restored to the balance of the leave year.
- "On Leave" attendance marks that the approval created are removed; a day
  where the employee actually clocked in is never touched.
"""

from datetime import date

from app.core.errors import PermissionError_, ValidationError
from app.extensions import db
from app.models import AttendanceRecord
from app.services.audit_service import audit
from app.services.leave_approval import can_decide, tenant_request
from app.services.leave_notifications import leave_cancelled

STARTED = "Leave that has started or ended can only be cancelled by an approver."


def _clear_calendar(request) -> int:
    marks = db.session.query(AttendanceRecord).filter(
        AttendanceRecord.employee_id == request.employee_id,
        AttendanceRecord.work_date >= request.start_date,
        AttendanceRecord.work_date <= request.end_date,
        AttendanceRecord.source == "leave",
        AttendanceRecord.check_in.is_(None))
    return marks.delete(synchronize_session=False)


def cancel_leave(principal, request_id: int, today: date | None = None) -> dict:
    from app.services.leave_service import _balance_line

    today = today or date.today()
    request = tenant_request(principal, request_id)
    is_requester = request.employee_id == principal.employee_id
    is_approver = can_decide(principal, request)
    if not (is_requester or is_approver):
        raise PermissionError_("You can only cancel your own leave requests.")
    if request.status not in ("Pending", "Approved"):
        raise ValidationError(message=f"A {request.status.lower()} request cannot be cancelled.")
    if request.status == "Approved" and request.start_date <= today and not is_approver:
        raise ValidationError(message=STARTED)

    # The start date's year decides which balance the request was charged to.
    balance = _balance_line(request.organisation_id, request.employee_id,
                            request.leave_type_id, request.start_date.year)
    if request.status == "Pending":
        # Never below zero, even if HR adjusted the balance after the request was made.
        balance.pending_days = max(0.0, float(balance.pending_days) - float(request.days))
    else:
        balance.taken_days = max(0.0, float(balance.taken_days) - float(request.days))
        _clear_calendar(request)
    by = "requester" if is_requester else "approver"
    request.status = "Cancelled"
    request.decision_comment = f"Cancelled by {by}"
    leave_cancelled(request, principal.user, by)
    audit("leave.cancelled", actor=principal.user, resource_type="leave_request",
          resource_id=request.id, summary=f"Leave request #{request.id} cancelled by {by}",
          organisation_id=request.organisation_id)
    db.session.commit()
    return request.to_dict()
