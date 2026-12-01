"""Approving or rejecting an attendance correction.

Approval snapshots the day as it was into the request (original_*), then
updates the attendance record, recomputing hours, lateness and status with
the same rules as clocking. The request row plus the audit entry (with the
before and after values) form the correction trail; nothing is deleted.
"""

from app.core.errors import NotFoundError, PermissionError_, ValidationError
from app.extensions import db
from app.models import AttendanceCorrection, Employee
from app.services.audit_service import audit
from app.services.notification_service import employee_users, notify_users
from app.utils.dates import hm, minutes_between, naive_utcnow
from .correction_rules import can_review
from .schedules import _get_or_create_record, _late_minutes, _schedule_for

LINK = "/app/attendance"


def _apply(correction, employee, reviewer) -> dict:
    record = _get_or_create_record(correction.organisation_id, employee.id, correction.work_date)
    before = {"checkIn": hm(record.check_in), "checkOut": hm(record.check_out),
              "status": record.status if record.id else None}
    # Keep the day as it was, so every change can be explained and undone by hand.
    correction.original_check_in, correction.original_check_out = record.check_in, record.check_out
    correction.original_status = before["status"]
    # A correction may fix one side only; the other recorded time is kept.
    record.check_in = correction.requested_check_in or record.check_in
    record.check_out = correction.requested_check_out or record.check_out
    if record.check_in:
        record.late_minutes, record.status = _late_minutes(
            employee.organisation, employee.department_id, record.check_in)
    if correction.kind in ("incorrect_lateness", "disputed_absence"):
        # The reviewer accepted that the day was worked on time.
        record.late_minutes, record.status = 0, "Present"
    # Hours worked; overtime is anything beyond the schedule's daily hours.
    worked = minutes_between(record.check_in, record.check_out) or 0
    schedule = _schedule_for(employee.organisation, employee.department_id)
    expected = float(schedule.daily_hours) if schedule else 8.0
    record.hours_worked = worked
    record.overtime_hours = round(max(0.0, worked - expected), 2)
    record.source, record.regularised_by_id = "correction", reviewer.id
    record.approved_at = naive_utcnow()
    db.session.flush()
    correction.attendance_record_id = record.id
    return {"before": before, "after": {"checkIn": hm(record.check_in),
                                        "checkOut": hm(record.check_out),
                                        "status": record.status}}


def decide_correction(principal, correction_id: int, decision: str, note: str | None) -> dict:
    # Locked so two reviewers cannot both decide the same request.
    correction = db.session.query(AttendanceCorrection).filter_by(
        id=correction_id, organisation_id=principal.organisation_id
    ).with_for_update(of=AttendanceCorrection).one_or_none()
    employee = db.session.get(Employee, correction.employee_id) if correction else None
    if correction is None or employee is None:
        raise NotFoundError("That correction request could not be found.")
    if not can_review(principal, correction, employee):
        raise PermissionError_("You cannot review this correction request.")
    if correction.status != "Pending":
        raise ValidationError(message=f"This request is already {correction.status.lower()}.")
    approved = decision == "approve"
    change = _apply(correction, employee, principal) if approved else None
    correction.status = "Approved" if approved else "Rejected"
    correction.reviewed_by_id, correction.reviewed_at = principal.id, naive_utcnow()
    correction.review_note = note
    audit(f"attendance.correction_{correction.status.lower()}", actor=principal.user,
          resource_type="attendance_correction", resource_id=correction.id,
          summary=f"Correction for {employee.full_name} on {correction.work_date} "
                  f"{correction.status.lower()}",
          organisation_id=principal.organisation_id, meta=change)
    notify_users(employee_users(principal.organisation_id, employee.id),
                 principal.organisation_id, f"Attendance correction {correction.status.lower()}",
                 f"Your correction for {correction.work_date:%d %b %Y} was "
                 f"{correction.status.lower()}.", kind="approval", link=LINK,
                 exclude_user_ids=(principal.id,))
    db.session.commit()
    return correction.to_dict()
