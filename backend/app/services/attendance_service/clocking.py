"""Clocking in and out."""

from datetime import datetime
from sqlalchemy import func

from app.core.errors import NotFoundError, ValidationError
from app.core.permissions import Permission
from app.extensions import db
from app.models import AttendanceRecord, Employee
from app.services.audit_service import audit
from app.utils.dates import hm, minutes_between
from .schedules import _get_or_create_record, _late_minutes, _schedule_for


# Clock in / out / manual
# ---------------------------------------------------------------------------
def _resolve_target(principal, employee_ref) -> Employee:
    """An ordinary employee can only clock themselves. Managers/HR may clock a
    named employee (kiosk or front-desk use), but only inside their own tenant."""
    can_act_for_others = principal.has_any(Permission.ATTENDANCE_MANUAL, Permission.ATTENDANCE_VIEW_ANY)
    if not employee_ref:
        employee_ref = principal.employee_id
    if not employee_ref:
        raise ValidationError(message="Your account is not linked to an employee record. Ask HR to link it.")
    emp = db.session.query(Employee).filter(
        Employee.organisation_id == principal.organisation_id,
        Employee.deleted_at.is_(None),
        (Employee.id == int(employee_ref)) if str(employee_ref).isdigit()
        else (func.lower(Employee.employee_number) == str(employee_ref).lower()),
    ).one_or_none()
    if not emp:
        raise NotFoundError("That employee could not be found.")
    if emp.id != principal.employee_id and not can_act_for_others:
        raise ValidationError(message="You can only clock in or out for yourself.")
    return emp


def clock_in(principal, payload: dict, now: datetime | None = None) -> dict:
    now = now or datetime.now()
    emp = _resolve_target(principal, payload.get("employee_id"))
    if not emp.is_active:
        raise ValidationError(message="This employee record is deactivated.")

    record = db.session.query(AttendanceRecord).filter_by(
        employee_id=emp.id, work_date=now.date()).one_or_none()
    if record and record.check_in:
        raise ValidationError(message=f"You already clocked in today at {hm(record.check_in)}.")

    record = record or _get_or_create_record(emp.organisation_id, emp.id, now.date())
    record.check_in = now.time().replace(microsecond=0)
    record.source = payload.get("source", "web")
    record.note = payload.get("note") or record.note
    late, status = _late_minutes(emp.organisation, emp.department_id, record.check_in)
    record.late_minutes = late
    record.status = status

    audit("attendance.clock_in", actor=principal.user, resource_type="attendance",
          resource_id=record.id, summary=f"{emp.full_name} clocked in at {hm(record.check_in)}",
          organisation_id=emp.organisation_id)
    db.session.commit()
    return {"message": f"Clocked in at {hm(record.check_in)}.", "record": record.to_dict()}


def clock_out(principal, payload: dict, now: datetime | None = None) -> dict:
    now = now or datetime.now()
    emp = _resolve_target(principal, payload.get("employee_id"))
    record = db.session.query(AttendanceRecord).filter_by(
        employee_id=emp.id, work_date=now.date()).one_or_none()
    if not record or not record.check_in:
        raise ValidationError(message="You need to clock in before you can clock out.")
    if record.check_out:
        raise ValidationError(message=f"You already clocked out today at {hm(record.check_out)}.")

    record.check_out = now.time().replace(microsecond=0)
    worked = minutes_between(record.check_in, record.check_out) or 0
    record.hours_worked = worked
    schedule = _schedule_for(emp.organisation, emp.department_id)
    expected = float(schedule.daily_hours) if schedule else 8.0
    record.overtime_hours = round(max(0.0, worked - expected), 2)

    audit("attendance.clock_out", actor=principal.user, resource_type="attendance",
          resource_id=record.id, summary=f"{emp.full_name} clocked out at {hm(record.check_out)}",
          organisation_id=emp.organisation_id)
    db.session.commit()
    return {"message": f"Clocked out at {hm(record.check_out)} after {worked:.1f} hours.",
            "record": record.to_dict()}
