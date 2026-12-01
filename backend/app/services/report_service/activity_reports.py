"""Attendance, leave and payroll reports."""

from datetime import date, timedelta

from app.core.permissions import Permission
from app.extensions import db
from app.models import AttendanceRecord, Employee, LeaveRequest
from app.models.payroll import PayrollRun


def _attendance(org_id, principal, filters):
    end = _parse_date(filters.get("end")) or date.today()
    # Default window: the 30 days up to the end date (today when not given).
    start = _parse_date(filters.get("start")) or (end - timedelta(days=30))
    rows = (db.session.query(AttendanceRecord)
            .join(Employee, Employee.id == AttendanceRecord.employee_id)
            .filter(AttendanceRecord.organisation_id == org_id,
                    AttendanceRecord.work_date >= start,
                    AttendanceRecord.work_date <= end,
                    Employee.deleted_at.is_(None))
            .order_by(AttendanceRecord.work_date.desc()).all())
    # Department managers are limited to their own department; HR may filter by any.
    if principal.has(Permission.ATTENDANCE_VIEW_DEPARTMENT):
        rows = [r for r in rows if r.employee and r.employee.department_id == principal.department_id]
    elif filters.get("departmentId"):
        rows = [r for r in rows if r.employee and r.employee.department_id == int(filters["departmentId"])]
    from app.utils.dates import hm

    columns = [("date", "Date"), ("employeeId", "Employee ID"), ("name", "Name"),
               ("department", "Department"), ("checkIn", "Clock in"), ("checkOut", "Clock out"),
               ("hours", "Hours"), ("lateMin", "Late (min)"), ("status", "Status")]
    data = [{"date": r.work_date.isoformat(),
             "employeeId": r.employee.employee_number if r.employee else "",
             "name": r.employee.full_name if r.employee else "",
             "department": r.employee.department_name if r.employee else "—",
             "checkIn": hm(r.check_in) or "", "checkOut": hm(r.check_out) or "",
             "hours": float(r.hours_worked or 0), "lateMin": r.late_minutes,
             "status": r.status} for r in rows]
    return columns, data


def _leave(org_id, principal, filters):
    year = int(filters.get("year") or date.today().year)
    rows = (db.session.query(LeaveRequest)
            .join(Employee, Employee.id == LeaveRequest.employee_id)
            .filter(LeaveRequest.organisation_id == org_id,
                    Employee.deleted_at.is_(None),
                    db.extract("year", LeaveRequest.start_date) == year)
            .order_by(LeaveRequest.start_date.desc()).all())
    # Department managers see only their own department's leave.
    if principal.has(Permission.LEAVE_VIEW_DEPARTMENT):
        rows = [r for r in rows if r.employee and r.employee.department_id == principal.department_id]
    columns = [("employeeId", "Employee ID"), ("name", "Name"), ("department", "Department"),
               ("type", "Leave type"), ("start", "From"), ("end", "To"), ("days", "Days"),
               ("status", "Status")]
    data = [{"employeeId": r.employee.employee_number if r.employee else "",
             "name": r.employee.full_name if r.employee else "",
             "department": r.employee.department_name if r.employee else "—",
             "type": r.leave_type.name if r.leave_type else "",
             "start": r.start_date.isoformat(), "end": r.end_date.isoformat(),
             "days": float(r.days or 0), "status": r.status} for r in rows]
    return columns, data


def _payroll(org_id, principal, filters):
    from app.services import payroll_service

    run = payroll_service.find_run(org_id, filters.get("period")) if filters.get("period") else None
    if run is None:
        # No period given: report the latest run, whatever its status.
        run = (db.session.query(PayrollRun).filter(PayrollRun.organisation_id == org_id)
               .order_by(PayrollRun.period_start.desc()).first())
    columns = [("employeeId", "Employee ID"), ("name", "Name"), ("department", "Department"),
               ("basic", "Basic"), ("allowances", "Allowances"), ("gross", "Gross"),
               ("paye", "PAYE"), ("nssf", "NSSF"), ("sha", "SHA"), ("ahl", "AHL"),
               ("other", "Other"), ("net", "Net pay")]
    if run is None:
        return columns, []
    register = payroll_service.get_register(org_id, run.id)
    # Built from the payroll register, so the export always matches the screen.
    data = [{k: row.get(k) for k, _ in columns} for row in register["rows"]]
    return columns, data


def _parse_date(value):
    from app.utils.dates import parse_date

    return parse_date(value) if value else None
