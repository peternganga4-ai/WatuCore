"""Who may decide a leave request, and the approve/reject decision itself.

Business rules:
- Nobody decides their own leave. Checked FIRST, before any permission
  shortcut, so even holders of LEAVE_MANAGE (company admins, HR) cannot.
- Company admins and HR managers (LEAVE_MANAGE) decide company-wide, inside
  their own tenant only (every query filters by organisation).
- Department managers (LEAVE_APPROVE) decide for their direct reports and their
  own department.
- Employees decide nothing.
"""

from datetime import timedelta

from sqlalchemy import func

from app.core.errors import NotFoundError, PermissionError_, ValidationError
from app.core.permissions import Permission
from app.extensions import db
from app.models import AttendanceRecord, LeaveRequest
from app.services.audit_service import audit
from app.services.leave_locks import request_query


def can_decide(principal, request) -> bool:
    if principal.employee_id is not None and principal.employee_id == request.employee_id:
        return False  # never one's own leave, whatever the permissions
    if principal.has(Permission.LEAVE_MANAGE):
        return True
    if not principal.has(Permission.LEAVE_APPROVE):
        return False
    employee = request.employee
    if employee and employee.manager_id and employee.manager_id == principal.employee_id:
        return True
    same_department = employee and employee.department_id == principal.department_id
    return bool(principal.department_id and same_department)


def tenant_request(principal, request_id: int) -> LeaveRequest:
    request = request_query(principal.organisation_id, request_id).one_or_none()  # locked
    if not request:
        raise NotFoundError("That leave request could not be found.")
    return request


def decide(principal, request_id: int, decision: str, comment=None) -> dict:
    from app.services.leave_notifications import leave_decided
    from app.services.leave_service import _balance_line

    decision = (decision or "").lower()
    if decision not in {"approve", "reject", "cancel"}:
        raise ValidationError({"decision": ["Decision must be approve or reject."]})
    request = tenant_request(principal, request_id)
    if request.status != "Pending":
        raise ValidationError(message=f"This request is already {request.status.lower()}.")
    if not can_decide(principal, request):
        raise PermissionError_("You are not allowed to decide this request.")

    balance = _balance_line(request.organisation_id, request.employee_id,
                            request.leave_type_id, request.start_date.year)
    balance.pending_days = max(0.0, float(balance.pending_days) - float(request.days))
    request.decided_by_user_id = principal.id
    request.decided_at = func.now()
    request.decision_comment = comment
    if decision == "approve":
        balance.taken_days = float(balance.taken_days) + float(request.days)
        request.status = "Approved"
        request.approver_id = principal.employee_id
        mark_calendar(request)
    else:
        request.status = "Rejected"
    leave_decided(request, principal.user)
    audit("leave.approved" if decision == "approve" else "leave.rejected",
          actor=principal.user, resource_type="leave_request", resource_id=request.id,
          summary=f"Leave request #{request.id} {request.status.lower()} by {principal.user.name}",
          organisation_id=request.organisation_id)
    db.session.commit()
    return request.to_dict()


def mark_calendar(request) -> None:
    """Approved leave shows as 'On Leave' in attendance for working days."""
    working = (request.employee.organisation.settings or {}).get("work_days") or [1, 2, 3, 4, 5]
    day = request.start_date
    while day <= request.end_date:
        if day.isoweekday() in working:
            record = db.session.query(AttendanceRecord).filter_by(
                employee_id=request.employee_id, work_date=day).one_or_none()
            if record is None:
                db.session.add(AttendanceRecord(
                    organisation_id=request.organisation_id, employee_id=request.employee_id,
                    work_date=day, status="On Leave", source="leave",
                    note=request.leave_type.name))
            elif not record.check_in:
                record.status = "On Leave"
                record.note = record.note or request.leave_type.name
        day += timedelta(days=1)
