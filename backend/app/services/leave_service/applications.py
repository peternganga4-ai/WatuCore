"""Applying for leave: server-side day counting, overlap and balance checks."""

from datetime import date, timedelta

from app.core.errors import PermissionError_, ValidationError
from app.core.permissions import Permission
from app.extensions import db
from app.models import LeaveRequest
from app.services.audit_service import audit
from app.services.leave_locks import lock_employee
from app.services.leave_notifications import leave_applied
from .balances import _balance_line
from .types import resolve_type


def count_days(start: date, end: date, organisation, leave_type) -> float:
    """Server-side day count. The browser never decides how many days are used."""
    if end < start:
        raise ValidationError({"endDate": ["The end date cannot be before the start date."]})
    working = (organisation.settings or {}).get("work_days") or [1, 2, 3, 4, 5]
    total, day = 0, start
    while day <= end:
        if day.isoweekday() in working:
            total += 1
        day += timedelta(days=1)
    return float(total)


def apply_leave(principal, payload: dict) -> dict:
    from app.services.employee_service import resolve_employee

    employee_ref = payload.get("employee_id") or principal.employee_id
    if not employee_ref:
        raise ValidationError(message="Your account is not linked to an employee record.")
    emp = resolve_employee(principal, employee_ref)
    if emp.id != principal.employee_id and not principal.has_any(
            Permission.LEAVE_APPROVE, Permission.LEAVE_MANAGE):
        raise PermissionError_("You can only apply for your own leave.")
    if not emp.is_active:
        raise ValidationError(message="This employee record is deactivated.")
    # Serialise this employee's applications so overlap and balance checks hold.
    lock_employee(emp.organisation_id, emp.id)

    type_ref = payload.get("type") or payload.get("leave_type_id")
    leave_type = resolve_type(emp.organisation_id, type_ref)
    start, end = payload["start_date"], payload["end_date"]
    days = count_days(start, end, emp.organisation, leave_type)
    if days <= 0:
        raise ValidationError({"startDate": ["Those dates contain no working days."]})

    clash = db.session.query(LeaveRequest).filter(
        LeaveRequest.employee_id == emp.id,
        LeaveRequest.status.in_(("Pending", "Approved")),
        LeaveRequest.start_date <= end,
        LeaveRequest.end_date >= start).first()
    if clash:
        raise ValidationError({"startDate": [
            f"This overlaps an existing {clash.status.lower()} request "
            f"({clash.start_date.isoformat()} to {clash.end_date.isoformat()})."]})

    balance = _balance_line(emp.organisation_id, emp.id, leave_type.id, start.year)
    # Every leave type is limited by its available balance. Carry-over only moves
    # unused days into next year; it never lets a request exceed what is available.
    if days > balance.remaining:
        raise ValidationError({"type": [
            f"Insufficient {leave_type.name} balance: {days:g} day(s) requested, "
            f"{max(0.0, balance.remaining):g} day(s) remaining."]})

    request = LeaveRequest(
        organisation_id=emp.organisation_id, employee_id=emp.id,
        leave_type_id=leave_type.id, start_date=start, end_date=end, days=days,
        reason=payload.get("reason"), handover=payload.get("handover"),
        status="Pending", applied_on=date.today(),
    )
    db.session.add(request)
    balance.pending_days = float(balance.pending_days or 0) + days
    leave_applied(request, principal.user)
    audit("leave.applied", actor=principal.user, resource_type="leave_request",
          summary=f"{emp.full_name} applied for {days:g} day(s) {leave_type.name}",
          organisation_id=emp.organisation_id)
    db.session.commit()
    return request.to_dict()
