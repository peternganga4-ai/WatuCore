"""Hours, lateness, status and overtime for one attendance day.

Clock-out, correction approval and manual entry all derive these from the
recorded times here, so every path gives the same answer for the same day.
Hours come only from the check-in and check-out, never from client input.
"""

from app.utils.dates import minutes_between
from .schedules import _late_minutes, _schedule_for

DEFAULT_DAILY_HOURS = 8.0


def expected_hours(employee) -> float:
    """The daily hours of the employee's schedule; 8 when none is configured."""
    schedule = _schedule_for(employee.organisation, employee.department_id)
    return float(schedule.daily_hours) if schedule else DEFAULT_DAILY_HOURS


def overtime(worked: float, expected: float) -> float:
    """Hours beyond the expected day, two decimals; never negative."""
    return round(max(0.0, float(worked) - float(expected)), 2)


def apply_lateness(record, employee) -> None:
    """Late minutes and Present/Late from the check-in; left alone without one."""
    if record.check_in:
        record.late_minutes, record.status = _late_minutes(
            employee.organisation, employee.department_id, record.check_in)


def apply_hours(record, employee) -> float:
    """Hours worked and overtime from the recorded times; both 0 if a time is missing."""
    worked = minutes_between(record.check_in, record.check_out) or 0
    record.hours_worked = worked
    record.overtime_hours = overtime(worked, expected_hours(employee))
    return worked
