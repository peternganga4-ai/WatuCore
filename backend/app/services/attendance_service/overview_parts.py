"""Building blocks of the daily attendance overview: tallies, absences, trend, departments."""

from datetime import timedelta

from app.core.permissions import Permission
from app.extensions import db
from app.models import AttendanceRecord
from .schedules import WEEKDAY_LABELS, _is_working_day
from .trends import trend


def _tally_records(employees, by_employee) -> tuple:
    """Rows and counts for employees who have an attendance record on the day."""
    rows, present, late, absent, on_leave, hours_total = [], 0, 0, 0, 0, 0.0
    for emp in employees:
        record = by_employee.get(emp.id)
        if record is None:
            continue  # no attendance row at all — counted in `absent` by _absent_rows
        rows.append(record.to_dict())
        hours_total += float(record.hours_worked or 0)
        if record.status == "Present":
            present += 1
        elif record.status == "Late":
            late += 1
            present += 1
        elif record.status == "On Leave":
            on_leave += 1
        elif record.status == "Absent":
            absent += 1
    return rows, present, late, absent, on_leave, hours_total


def _absent_rows(employees, rows, on_date, org) -> int:
    """Append an 'Absent' row for each employee with no record on a working day."""
    added = 0
    recorded = {r["employeeRef"] for r in rows}
    for emp in employees:
        if emp.id not in recorded and _is_working_day(on_date, org):
            added += 1
            rows.append({
                "id": None, "employeeId": emp.employee_number, "employeeRef": emp.id,
                "name": emp.full_name, "department": emp.department_name or "—",
                "date": on_date.isoformat(), "checkIn": None, "checkOut": None,
                "hours": 0.0, "overtime": 0.0, "lateMin": 0, "status": "Absent",
                "source": "system", "note": "No clock-in recorded",
            })
    return added


def _week_trend(principal, on_date) -> list:
    trend = []
    for offset in range(6, -1, -1):
        day = on_date - timedelta(days=offset)
        day_rows = db.session.query(AttendanceRecord).filter(
            AttendanceRecord.organisation_id == principal.organisation_id,
            AttendanceRecord.work_date == day).all()
        if not principal.has(Permission.ATTENDANCE_VIEW_ANY):
            day_rows = [row for row in day_rows if row.employee and
                        row.employee.department_id == principal.department_id]
        day_present = sum(1 for r in day_rows if r.status in ("Present", "Late", "Remote"))
        trend.append({"label": WEEKDAY_LABELS[day.weekday()], "date": day.isoformat(),
                      "present": day_present,
                      "late": sum(1 for r in day_rows if r.status == "Late"),
                      "absent": sum(1 for r in day_rows if r.status == "Absent")})
    return trend


def _by_department(rows) -> list:
    dept_counts: dict[str, dict] = {}
    for row in rows:
        bucket = dept_counts.setdefault(row["department"] or "—",
                                        {"label": row["department"] or "—", "present": 0,
                                         "late": 0, "absent": 0})
        if row["status"] in ("Present", "Remote"):
            bucket["present"] += 1
        elif row["status"] == "Late":
            bucket["late"] += 1
        elif row["status"] == "Absent":
            bucket["absent"] += 1
    return sorted(dept_counts.values(), key=lambda d: d["present"], reverse=True)


def _latest_run(organisation_id):
    try:
        from app.models import PayrollRun

        return (db.session.query(PayrollRun)
                .filter(PayrollRun.organisation_id == organisation_id)
                .order_by(PayrollRun.period_start.desc()).first())
    except Exception:  # noqa: BLE001
        return None
