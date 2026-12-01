"""Work schedules, lateness and attendance-record helpers."""

from datetime import date, time, timedelta

from app.extensions import db
from app.models import AttendanceRecord, WorkSchedule


WEEKDAY_LABELS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def _schedule_for(organisation, department_id=None) -> WorkSchedule | None:
    query = db.session.query(WorkSchedule).filter(WorkSchedule.organisation_id == organisation.id)
    # A department's own schedule takes precedence over the organisation default.
    if department_id:
        specific = query.filter(WorkSchedule.department_id == department_id).first()
        if specific:
            return specific
    return query.filter(WorkSchedule.department_id.is_(None)).first()


def _working_days(organisation) -> list[int]:
    settings = organisation.settings or {}
    return settings.get("work_days") or [1, 2, 3, 4, 5]


def _is_working_day(day: date, organisation) -> bool:
    return day.isoweekday() in _working_days(organisation)


def _late_minutes(organisation, department_id, check_in: time) -> tuple[int, str]:
    """Late minutes relative to the work schedule's start plus grace period."""
    schedule = _schedule_for(organisation, department_id)
    settings = organisation.settings or {}
    if schedule:
        start, grace = schedule.start_time, schedule.grace_minutes
    else:
        # No schedule configured: use the organisation settings (default 08:00, 15 min grace).
        raw_start = settings.get("work_day_start", "08:00")
        hours, minutes = (int(x) for x in str(raw_start).split(":")[:2])
        start, grace = time(hours, minutes), int(settings.get("late_grace_minutes", 15))

    # Late only after the grace period; arriving within it counts as Present.
    expected = start.hour * 60 + start.minute + grace
    actual = check_in.hour * 60 + check_in.minute
    late = max(0, actual - expected)
    return late, ("Late" if late > 0 else "Present")


def _get_or_create_record(organisation_id: int, employee_id: int, work_date: date) -> AttendanceRecord:
    record = db.session.query(AttendanceRecord).filter_by(
        employee_id=employee_id, work_date=work_date).one_or_none()
    if record is None:
        record = AttendanceRecord(
            organisation_id=organisation_id, employee_id=employee_id,
            work_date=work_date, status="Present", source="web",
        )
        db.session.add(record)
    return record


def _date_range(start: date, end: date):
    day = start
    while day <= end:
        yield day
        day += timedelta(days=1)


def _hours_label(hours) -> str:
    if not hours:
        return "—"
    total_minutes = int(round(float(hours) * 60))
    return f"{total_minutes // 60}h {total_minutes % 60:02d}m"
