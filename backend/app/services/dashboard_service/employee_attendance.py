"""The employee dashboard's attendance card."""

from calendar import monthrange
from datetime import date, timedelta

from app.extensions import db
from app.models import AttendanceRecord
from app.services.attendance_service.schedules import _is_working_day


def attendance_summary(organisation, employee_id: int, today: date) -> dict:
    """Days clocked in this month against the month's working days.

    Only days with a clock-in count: "On Leave" marks created by leave approval
    and HR "Absent" rows are attendance records too, but not days worked. The
    target uses the organisation's work days, not every calendar day.
    """
    first = today.replace(day=1)
    days_in_month = monthrange(today.year, today.month)[1]
    month = [first + timedelta(days=offset) for offset in range(days_in_month)]
    attended = db.session.query(AttendanceRecord.id).filter(
        AttendanceRecord.organisation_id == organisation.id,
        AttendanceRecord.employee_id == employee_id,
        AttendanceRecord.check_in.isnot(None),
        AttendanceRecord.work_date >= first,
        AttendanceRecord.work_date <= today).count()
    return {"attendanceThisMonth": attended,
            "attendanceTarget": sum(1 for day in month if _is_working_day(day, organisation))}
