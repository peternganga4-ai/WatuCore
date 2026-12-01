"""Attendance trend and rate trend."""

from datetime import date, timedelta
from sqlalchemy import func

from app.core.permissions import Permission
from app.extensions import db
from app.models import AttendanceRecord, Employee
from .schedules import WEEKDAY_LABELS, _date_range, _is_working_day


def trend(principal, days: int = 7, department_id=None) -> list[dict]:
    end = date.today()
    employees = db.session.query(Employee.id).filter(
        Employee.organisation_id == principal.organisation_id,
        Employee.is_active.is_(True), Employee.deleted_at.is_(None))
    if not principal.has(Permission.ATTENDANCE_VIEW_ANY):
        department_id = principal.department_id
    if department_id:
        employees = employees.filter(Employee.department_id == int(department_id))
    headcount = employees.count()

    result = []
    for offset in range(days - 1, -1, -1):
        day = end - timedelta(days=offset)
        query = db.session.query(AttendanceRecord.status, func.count(AttendanceRecord.id)).join(\
            Employee, Employee.id == AttendanceRecord.employee_id)\
            .filter(AttendanceRecord.organisation_id == principal.organisation_id,
                    AttendanceRecord.work_date == day)
        if department_id:
            query = query.filter(Employee.department_id == int(department_id))
        rows = query.group_by(AttendanceRecord.status).all()
        counts = {status: total for status, total in rows}
        present = counts.get("Present", 0) + counts.get("Remote", 0)
        result.append({
            "label": WEEKDAY_LABELS[day.weekday()],
            "date": day.isoformat(),
            "present": present,
            "late": counts.get("Late", 0),
            "absent": max(counts.get("Absent", 0), headcount - sum(counts.values()) if counts else 0),
            "headcount": headcount,
        })
    return result


def rate_trend(principal, months: int = 6) -> list[dict]:
    today = date.today()
    headcount_query = db.session.query(func.count(Employee.id)).filter(
        Employee.organisation_id == principal.organisation_id,
        Employee.is_active.is_(True), Employee.deleted_at.is_(None))
    scoped_department = None if principal.has(Permission.ATTENDANCE_VIEW_ANY) else principal.department_id
    if scoped_department:
        headcount_query = headcount_query.filter(Employee.department_id == scoped_department)
    headcount = headcount_query.scalar() or 0
    out = []
    for back in range(months - 1, -1, -1):
        year = today.year
        month = today.month - back
        while month <= 0:
            month += 12
            year -= 1
        start = date(year, month, 1)
        end = (date(year + (month == 12), month % 12 + 1, 1)) - timedelta(days=1)
        working = [d for d in _date_range(start, end) if _is_working_day(d, principal.user.organisation)]
        present_query = db.session.query(func.count(AttendanceRecord.id)).join(
            Employee, Employee.id == AttendanceRecord.employee_id).filter(
            AttendanceRecord.organisation_id == principal.organisation_id,
            AttendanceRecord.work_date >= start, AttendanceRecord.work_date <= end,
            AttendanceRecord.status.in_(("Present", "Late", "Remote")))
        if scoped_department:
            present_query = present_query.filter(Employee.department_id == scoped_department)
        present = present_query.scalar() or 0
        expected = max(1, len(working) * max(1, headcount))
        out.append({"label": start.strftime("%b"), "period": start.isoformat()[:7],
                    "value": round(min(100.0, present / expected * 100), 1)})
    return out
