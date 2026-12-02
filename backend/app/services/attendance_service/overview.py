"""Attendance overview for a day."""

from datetime import date

from app.extensions import db
from app.models import AttendanceRecord, Employee
from .corrections import _scope
from .visibility import employee_filter, payroll_summary
from .overview_parts import _absent_rows, _by_department, _latest_run, _tally_records, _week_trend


def overview(principal, on_date: date | None = None, department_id=None) -> dict:
    on_date = on_date or date.today()
    org = principal.user.organisation
    employees = db.session.query(Employee).filter(
        Employee.organisation_id == principal.organisation_id,
        Employee.is_active.is_(True),
        Employee.deleted_at.is_(None),
        employee_filter(principal, department_id)).all()

    records = _scope(principal).filter(AttendanceRecord.work_date == on_date).all()
    by_employee = {r.employee_id: r for r in records}
    rows, present, late, absent, on_leave, hours_total = _tally_records(employees, by_employee)
    expected = len(employees)
    absent += _absent_rows(employees, rows, on_date, org)

    attendance_rate = round(((present) / expected) * 100, 1) if expected else 0.0
    avg_hours = round(hours_total / max(1, len([r for r in rows if r["checkIn"]])), 2)
    payroll, payroll_period = payroll_summary(principal, _latest_run(principal.organisation_id))
    return {
        "date": on_date.isoformat(),
        "summary": {
            "expected": expected,
            "present": present,
            "late": late,
            "absent": absent,
            "onLeave": on_leave,
            "avgHours": avg_hours,
            "rate": attendance_rate,
            "payroll": payroll,
            "payrollPeriod": payroll_period,
        },
        "records": rows,
        "trend": _week_trend(principal, on_date),
        "byDepartment": _by_department(rows),
    }
