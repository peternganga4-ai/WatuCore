"""HR manual entries, scoping and today's record."""

from datetime import date

from app.core.errors import NotFoundError, ValidationError
from app.core.permissions import Permission
from app.extensions import db
from app.models import AttendanceRecord, Employee
from app.services.audit_service import audit
from app.utils.dates import minutes_between
from .schedules import _get_or_create_record, _late_minutes


def manual_entry(principal, payload: dict) -> dict:
    """HR correction for a missed clock-in or clock-out."""
    emp = db.session.query(Employee).filter(
        Employee.id == payload["employee_id"],
        Employee.organisation_id == principal.organisation_id,
        Employee.deleted_at.is_(None)).one_or_none()
    if not emp:
        raise NotFoundError("That employee could not be found.")
    if payload["date"] > date.today():
        raise ValidationError({"date": ["Attendance cannot be recorded for a future date."]})

    record = _get_or_create_record(emp.organisation_id, emp.id, payload["date"])
    record.check_in = payload["check_in"]
    record.check_out = payload.get("check_out")
    record.source = "manual"
    record.note = payload.get("note")
    record.regularised_by_id = principal.id

    if record.check_out:
        # TODO: always derive hours from the times; client-sent hours are trusted today.
        worked = payload.get("hours") or minutes_between(record.check_in, record.check_out) or 0
        record.hours_worked = worked
    else:
        record.hours_worked = 0
    late, status = _late_minutes(emp.organisation, emp.department_id, record.check_in)
    record.late_minutes = late
    record.status = payload.get("status") or status

    audit("attendance.manual_entry", actor=principal.user, resource_type="attendance",
          resource_id=record.id,
          summary=f"Regularised {emp.full_name} on {payload['date'].isoformat()}",
          organisation_id=emp.organisation_id)
    db.session.commit()
    return {"message": "Attendance record saved.", "record": record.to_dict()}


# Read models
# ---------------------------------------------------------------------------
def _scope(principal):
    query = db.session.query(AttendanceRecord).join(Employee, Employee.id == AttendanceRecord.employee_id)
    query = query.filter(AttendanceRecord.organisation_id == principal.organisation_id,
                         Employee.deleted_at.is_(None))
    if principal.has(Permission.ATTENDANCE_VIEW_ANY):
        return query
    if principal.department_id:
        return query.filter(Employee.department_id == principal.department_id)
    return query.filter(AttendanceRecord.employee_id == principal.employee_id)


def my_today(principal) -> dict:
    if not principal.employee_id:
        return {"record": None, "state": "unlinked"}
    record = db.session.query(AttendanceRecord).filter_by(
        employee_id=principal.employee_id, work_date=date.today()).one_or_none()
    state = "checked_out" if record and record.check_out else ("checked_in" if record and record.check_in else "not_in")
    return {"record": record.to_dict() if record else None, "state": state}
