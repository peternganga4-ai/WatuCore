"""Rules for HR manual attendance entries.

- Nobody enters their own attendance, whatever their permissions.
- The employee must be active.
- The day is today or within the last MANUAL_WINDOW_DAYS, in the company's
  time zone (Africa/Nairobi by default), and not an approved leave day.
- Check-out, when given, is strictly after check-in on the same day; overnight
  manual entries are refused (clock-in and clock-out are unaffected).
- A reason of at least MIN_REASON_LENGTH characters after trimming.
Everything is checked before any attendance record is created or changed.
"""

from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from app.core.errors import PermissionError_, ValidationError
from app.extensions import db
from app.models import LeaveRequest
from app.services.engagement_service.reactors import company_timezone
from .schedules import _is_working_day

MANUAL_WINDOW_DAYS = 60
MIN_REASON_LENGTH = 5


def company_today(organisation) -> date:
    """Today's date in the company's time zone, not the server's."""
    return datetime.now(ZoneInfo(company_timezone(organisation))).date()


def _on_approved_leave(employee, day: date) -> bool:
    """A working day inside approved leave, as the leave calendar marks it."""
    if not _is_working_day(day, employee.organisation):
        return False
    return db.session.query(LeaveRequest.id).filter(
        LeaveRequest.organisation_id == employee.organisation_id,
        LeaveRequest.employee_id == employee.id, LeaveRequest.status == "Approved",
        LeaveRequest.start_date <= day, LeaveRequest.end_date >= day).first() is not None


def _date_errors(employee, day: date, today: date) -> list[str]:
    if day > today:
        return ["Attendance cannot be recorded for a future date."]
    if day < today - timedelta(days=MANUAL_WINDOW_DAYS):
        return [f"Manual entries are accepted for the last {MANUAL_WINDOW_DAYS} days."]
    if _on_approved_leave(employee, day):
        return ["The employee is on approved leave that day."]
    return []


def validate_manual(principal, employee, payload: dict, today: date | None = None) -> str:
    """Raises if the entry breaks a rule; returns the trimmed reason."""
    if principal.employee_id is not None and principal.employee_id == employee.id:
        raise PermissionError_("You cannot enter your own attendance. Ask another HR user.")
    if not employee.is_active:
        raise ValidationError(message="This employee record is deactivated.")
    today = today or company_today(employee.organisation)
    errors = {}
    date_errors = _date_errors(employee, payload["date"], today)
    if date_errors:
        errors["date"] = date_errors
    check_in, check_out = payload["check_in"], payload.get("check_out")
    if check_out is not None and check_out <= check_in:
        errors["checkOut"] = ["The check-out time must be after the check-in time on the same day."]
    reason = (payload.get("note") or "").strip()
    if len(reason) < MIN_REASON_LENGTH:
        errors["note"] = [f"Give a reason of at least {MIN_REASON_LENGTH} characters."]
    if errors:
        raise ValidationError(errors)
    return reason
