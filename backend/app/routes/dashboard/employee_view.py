"""The signed-in employee's own dashboard."""

from datetime import date

from flask import jsonify
from flask_jwt_extended import jwt_required

from app.core.errors import ValidationError
from app.extensions import db
from app.models import Goal, LeaveRequest, Organisation
from app.services.dashboard_service.employee_attendance import attendance_summary
from app.services.dashboard_service.employee_leave import leave_summary
from app.services.dashboard_service.employee_payslip import payslip_summary
from .blueprint import _principal, bp


@bp.get("/employee")
@jwt_required()
def employee():
    """Summary cards for the caller's own linked employee record only.

    Every figure comes from the same services and tables as its module (leave
    balances, released payslips, attendance records), so the cards cannot
    contradict the leave, payslip and attendance pages.
    """
    principal = _principal()
    if not principal.employee_id:
        raise ValidationError(message="Your account is not linked to an employee record.")
    organisation_id, employee_id = principal.organisation_id, principal.employee_id
    goals = db.session.query(Goal).filter_by(
        organisation_id=organisation_id, employee_id=employee_id).all()
    pending = db.session.query(LeaveRequest.id).filter_by(
        organisation_id=organisation_id, employee_id=employee_id, status="Pending").count()
    return jsonify({"greeting": "Karibu",
                    **attendance_summary(db.session.get(Organisation, organisation_id),
                                         employee_id, date.today()),
                    **leave_summary(organisation_id, employee_id),
                    **payslip_summary(organisation_id, principal.employee),
                    "pendingRequests": pending,
                    "goalsOnTrack": sum(1 for goal in goals
                                        if goal.status in ("On Track", "In Progress"))})
