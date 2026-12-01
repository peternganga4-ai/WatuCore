"""Monthly calendar and employee history."""

from datetime import date, timedelta

from app.core.errors import ValidationError
from app.extensions import db
from app.models import AttendanceRecord
from app.utils.dates import hm
from .corrections import _scope
from .schedules import WEEKDAY_LABELS, _date_range, _hours_label, _is_working_day


def month_calendar(principal, month=None, year=None) -> dict:
    """Day-by-day grid for the attendance calendar screen. Days with no data are
    still emitted (as weekend/working markers) so the frontend can draw a full month."""
    import calendar as _calendar

    today = date.today()
    month, year = int(month or today.month), int(year or today.year)
    if not 1 <= month <= 12:
        raise ValidationError({"month": ["Month must be between 1 and 12."]})
    first = date(year, month, 1)
    last = date(year, month, _calendar.monthrange(year, month)[1])

    rows = (_scope(principal)
            .filter(AttendanceRecord.work_date >= first, AttendanceRecord.work_date <= last)
            .all())
    by_day: dict[date, dict] = {}
    for record in rows:
        bucket = by_day.setdefault(record.work_date, {"present": 0, "late": 0, "absent": 0,
                                                     "onLeave": 0, "hours": 0.0})
        bucket["hours"] = round(bucket["hours"] + float(record.hours_worked or 0), 2)
        if record.status == "Late":
            bucket["late"] += 1
            bucket["present"] += 1
        elif record.status == "Present":
            bucket["present"] += 1
        elif record.status == "On Leave":
            bucket["onLeave"] += 1
        elif record.status == "Absent":
            bucket["absent"] += 1

    days = []
    day = first
    while day <= last:
        bucket = by_day.get(day, {"present": 0, "late": 0, "absent": 0, "onLeave": 0, "hours": 0.0})
        days.append({"date": day.isoformat(), "day": day.day,
                     "weekday": WEEKDAY_LABELS[day.weekday()],
                     "isWeekend": day.isoweekday() > 5, **bucket})
        day += timedelta(days=1)
    return {"month": month, "year": year, "label": first.strftime("%B %Y"), "days": days}


def employee_history(principal, employee_ref, start: date | None = None, end: date | None = None) -> dict:
    from app.services.employee_service import resolve_employee

    emp = resolve_employee(principal, employee_ref)
    end = end or date.today()
    start = start or (end - timedelta(days=45))
    records = (db.session.query(AttendanceRecord)
               .filter(AttendanceRecord.employee_id == emp.id,
                       AttendanceRecord.work_date >= start,
                       AttendanceRecord.work_date <= end)
               .order_by(AttendanceRecord.work_date.desc()).all())
    working = [d for d in _date_range(start, end) if _is_working_day(d, principal.user.organisation)]
    present_days = {r.work_date for r in records if r.status in ("Present", "Late", "Remote")}
    month_prefix = f"{date.today().year:04d}-{date.today().month:02d}"
    return {
        "employee": {"id": emp.id, "name": emp.full_name, "employeeId": emp.employee_number,
                     "department": emp.department_name},
        "history": [{
            "id": r.id, "date": r.work_date.isoformat(), "checkIn": hm(r.check_in),
            "checkOut": hm(r.check_out), "status": r.status, "hours": float(r.hours_worked or 0),
            "hoursLabel": _hours_label(r.hours_worked), "lateMin": r.late_minutes,
            "note": r.note or "", "overtime": float(r.overtime_hours or 0),
        } for r in records],
        "summary": {
            "daysPresent": len(present_days),
            "daysExpected": len(working),
            "rate": round(len(present_days) / len(working) * 100, 1) if working else 0.0,
            "thisMonthPresent": len([d for d in present_days if d.isoformat().startswith(month_prefix)]),
            "lateCount": len([r for r in records if r.status == "Late"]),
            "avgHours": round(sum(float(r.hours_worked or 0) for r in records) / len(records), 2) if records else 0.0,
        },
    }
