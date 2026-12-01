"""Rules for attendance correction requests.

- Employees request corrections for their own record only, for a past or
  current day within CORRECTION_WINDOW_DAYS; one pending request per day.
- HR (ATTENDANCE_MANUAL) reviews any request in the tenant; a department
  manager (ATTENDANCE_VIEW_DEPARTMENT) reviews requests from their own
  department. Nobody reviews their own request.
"""

from datetime import date, timedelta

from app.core.errors import ValidationError
from app.core.permissions import Permission

CORRECTION_WINDOW_DAYS = 60
NEEDS_CHECK_IN = ("missed_clock_in",)
NEEDS_CHECK_OUT = ("missed_clock_out",)
NEEDS_A_TIME = ("wrong_time",)


def can_review(principal, correction, employee) -> bool:
    # Checked first: HR rights never allow deciding your own correction.
    if correction.employee_id == principal.employee_id:
        return False
    if principal.has(Permission.ATTENDANCE_MANUAL):
        return True
    return (principal.has(Permission.ATTENDANCE_VIEW_DEPARTMENT)
            and principal.department_id is not None
            and employee.department_id == principal.department_id)


def validate_request(payload: dict, today: date | None = None) -> None:
    today = today or date.today()
    work_date, kind = payload["date"], payload["kind"]
    check_in, check_out = payload.get("check_in"), payload.get("check_out")
    errors = {}
    if work_date > today:
        errors["date"] = ["You cannot request a correction for a future day."]
    elif work_date < today - timedelta(days=CORRECTION_WINDOW_DAYS):
        errors["date"] = [f"Corrections are accepted for the last {CORRECTION_WINDOW_DAYS} days."]
    if kind in NEEDS_CHECK_IN and not check_in:
        errors["checkIn"] = ["Enter the time you started work."]
    if kind in NEEDS_CHECK_OUT and not check_out:
        errors["checkOut"] = ["Enter the time you finished work."]
    if kind in NEEDS_A_TIME and not (check_in or check_out):
        errors["checkIn"] = ["Enter the correct clock-in or clock-out time."]
    if check_in and check_out and check_out <= check_in:
        errors["checkOut"] = ["The clock-out time must be after the clock-in time."]
    if errors:
        raise ValidationError(errors)
