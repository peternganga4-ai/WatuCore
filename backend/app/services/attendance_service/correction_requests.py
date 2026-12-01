"""Submitting, listing and cancelling attendance correction requests."""

from app.core.errors import ConflictError, NotFoundError, PermissionError_, ValidationError
from app.core.permissions import Permission
from app.extensions import db
from app.models import AttendanceCorrection, AttendanceRecord, Employee
from app.services.audit_service import audit
from app.services.leave_locks import lock_employee
from app.services.notification_service import active_tenant_users, notify_users, principal_for
from .correction_rules import can_review, validate_request

LINK = "/app/attendance"


def _own_employee(principal) -> Employee:
    if not principal.employee_id:
        raise ValidationError(message="Your account is not linked to an employee record.")
    return principal.employee


def submit_correction(principal, payload: dict) -> dict:
    employee = _own_employee(principal)
    validate_request(payload)
    # Serialise this employee's requests so two submissions cannot both pass the check.
    lock_employee(principal.organisation_id, employee.id)
    duplicate = db.session.query(AttendanceCorrection.id).filter_by(
        employee_id=employee.id, work_date=payload["date"], status="Pending").first()
    if duplicate:
        raise ConflictError("You already have a pending correction for that day.")
    record = db.session.query(AttendanceRecord).filter_by(
        employee_id=employee.id, work_date=payload["date"]).one_or_none()
    correction = AttendanceCorrection(
        organisation_id=principal.organisation_id, employee_id=employee.id,
        attendance_record_id=record.id if record else None, work_date=payload["date"],
        kind=payload["kind"], requested_check_in=payload.get("check_in"),
        requested_check_out=payload.get("check_out"), reason=payload["reason"].strip(),
        requested_by_id=principal.id)
    db.session.add(correction)
    db.session.flush()
    audit("attendance.correction_requested", actor=principal.user,
          resource_type="attendance_correction", resource_id=correction.id,
          summary=f"{employee.full_name} requested a correction for {payload['date']}",
          organisation_id=principal.organisation_id)
    reviewers = [user for user in active_tenant_users(principal.organisation_id)
                 if can_review(principal_for(user), correction, employee)]
    notify_users(reviewers, principal.organisation_id, "Attendance correction requested",
                 f"{employee.full_name} asked to correct {payload['date']:%d %b %Y}.",
                 kind="approval", link=LINK, exclude_user_ids=(principal.id,))
    db.session.commit()
    return correction.to_dict()


def list_corrections(principal, status: str | None = None) -> list[dict]:
    """Own requests, plus those the caller may review (tenant for HR, department for managers)."""
    query = (db.session.query(AttendanceCorrection, Employee)
             .join(Employee, Employee.id == AttendanceCorrection.employee_id)
             .filter(AttendanceCorrection.organisation_id == principal.organisation_id))
    if not principal.has(Permission.ATTENDANCE_MANUAL):
        own = AttendanceCorrection.employee_id == (principal.employee_id or 0)
        if principal.has(Permission.ATTENDANCE_VIEW_DEPARTMENT) and principal.department_id:
            own = own | (Employee.department_id == principal.department_id)
        query = query.filter(own)
    if status:
        query = query.filter(AttendanceCorrection.status == status)
    rows = query.order_by(AttendanceCorrection.created_at.desc()).all()
    return [{**row.to_dict(), "name": employee.full_name,
             "canReview": row.status == "Pending" and can_review(principal, row, employee)}
            for row, employee in rows]


def cancel_correction(principal, correction_id: int) -> dict:
    correction = db.session.query(AttendanceCorrection).filter_by(
        id=correction_id, organisation_id=principal.organisation_id).one_or_none()
    if correction is None or correction.employee_id != principal.employee_id:
        raise NotFoundError("That correction request could not be found.")
    if correction.status != "Pending":
        raise PermissionError_("Only a pending request can be cancelled.")
    correction.status = "Cancelled"
    audit("attendance.correction_cancelled", actor=principal.user,
          resource_type="attendance_correction", resource_id=correction.id,
          summary=f"Correction #{correction.id} cancelled by the requester",
          organisation_id=principal.organisation_id)
    db.session.commit()
    return correction.to_dict()
