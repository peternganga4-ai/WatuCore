"""Attendance, leave, payroll and recruitment snapshots."""

from datetime import date, timedelta
from sqlalchemy import func

from app.extensions import db
from app.models import Application, AttendanceRecord, Employee, JobPosting, LeaveRequest
from app.models.payroll import PayrollRun
from .workforce import WEEKDAY_LABELS, _active_employees


def attendance_snapshot(organisation_id: int, days: int = 7, department_id=None) -> dict:
    today = date.today()
    headcount_total = _active_employees(organisation_id, department_id).count()
    query = db.session.query(AttendanceRecord).join(Employee, Employee.id == AttendanceRecord.employee_id).filter(
        AttendanceRecord.organisation_id == organisation_id,
        AttendanceRecord.work_date == today).all()
    if department_id is not None:
        query = [row for row in query if row.employee and row.employee.department_id == department_id]
    today_rows = query
    # Late and remote days still count as present; lateness is reported separately.
    present = sum(1 for r in today_rows if r.status in ("Present", "Remote", "Late"))
    late = sum(1 for r in today_rows if r.status == "Late")
    on_leave = sum(1 for r in today_rows if r.status == "On Leave")

    trend = []
    for offset in range(days - 1, -1, -1):
        day = today - timedelta(days=offset)
        query = db.session.query(AttendanceRecord.status, func.count(AttendanceRecord.id)).join(
            Employee, Employee.id == AttendanceRecord.employee_id).filter(
            AttendanceRecord.organisation_id == organisation_id,
            AttendanceRecord.work_date == day)
        if department_id is not None:
            query = query.filter(Employee.department_id == department_id)
        rows = query.group_by(AttendanceRecord.status).all()
        counts = {status: total for status, total in rows}
        trend.append({"label": WEEKDAY_LABELS[day.weekday()], "date": day.isoformat(),
                      "present": counts.get("Present", 0) + counts.get("Remote", 0)
                      + counts.get("Late", 0),
                      "late": counts.get("Late", 0),
                      "absent": counts.get("Absent", 0)})
    # Measured against all active staff, so anyone without a record today counts as absent.
    rate = round(present / headcount_total * 100, 1) if headcount_total else 0.0
    return {"present": present, "late": late, "onLeave": on_leave,
            "expected": headcount_total, "rate": rate, "trend": trend}


def leave_snapshot(organisation_id: int, department_id=None) -> dict:
    today = date.today()
    base = db.session.query(func.count(LeaveRequest.id)).join(
        Employee, Employee.id == LeaveRequest.employee_id).filter(
        LeaveRequest.organisation_id == organisation_id)
    if department_id is not None:
        base = base.filter(Employee.department_id == department_id)
    pending = base.filter(
        LeaveRequest.status == "Pending").scalar() or 0
    on_leave = base.filter(
        LeaveRequest.status == "Approved",
        LeaveRequest.start_date <= today, LeaveRequest.end_date >= today).scalar() or 0
    approved_this_year = base.filter(
        LeaveRequest.status == "Approved",
        db.extract("year", LeaveRequest.start_date) == today.year).scalar() or 0
    return {"pending": pending, "onLeaveToday": on_leave, "approvedThisYear": approved_this_year}


def payroll_snapshot(organisation_id: int) -> dict:
    run = (db.session.query(PayrollRun)
           .filter(PayrollRun.organisation_id == organisation_id)
           .order_by(PayrollRun.period_start.desc()).first())
    if not run:
        return {"period": None, "net": 0, "gross": 0, "status": "None"}
    return {"period": run.period, "net": run.net_total, "gross": run.gross_total,
            "employerCost": run.employer_cost, "status": run.status,
            "payDate": run.pay_date.isoformat() if run.pay_date else None}


def recruitment_snapshot(organisation_id: int) -> dict:
    open_jobs = db.session.query(func.count(JobPosting.id)).filter(
        JobPosting.organisation_id == organisation_id,
        JobPosting.status == "Open").scalar() or 0
    applications = db.session.query(func.count(Application.id)).filter(
        Application.organisation_id == organisation_id).scalar() or 0
    # Every candidate past the first screen and still in the running.
    shortlisted = db.session.query(func.count(Application.id)).filter(
        Application.organisation_id == organisation_id,
        Application.stage.in_(("Shortlisted", "Interviewed", "Offered"))).scalar() or 0
    return {"openJobs": open_jobs, "applications": applications, "shortlisted": shortlisted}
