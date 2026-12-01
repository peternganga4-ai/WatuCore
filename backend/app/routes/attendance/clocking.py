"""Clock-in, clock-out and manual attendance entries."""

from flask import jsonify
from flask_jwt_extended import jwt_required

from app.core.permissions import Permission
from app.routes.common import body, require
from app.schemas.base import load_or_raise
from app.schemas.operations import ClockSchema, ManualAttendanceSchema
from app.services import attendance_service, auth_service
from .blueprint import bp


@bp.post("/clock-in")
@jwt_required()
def clock_in():
    principal = auth_service.current_principal()
    payload = load_or_raise(ClockSchema(), body())
    if payload.get("employee_id") and payload["employee_id"] != principal.employee_id:
        require(principal, Permission.ATTENDANCE_MANUAL)
    return jsonify(attendance_service.clock_in(principal, payload))


@bp.post("/clock-out")
@jwt_required()
def clock_out():
    principal = auth_service.current_principal()
    payload = load_or_raise(ClockSchema(), body())
    if payload.get("employee_id") and payload["employee_id"] != principal.employee_id:
        require(principal, Permission.ATTENDANCE_MANUAL)
    return jsonify(attendance_service.clock_out(principal, payload))


@bp.post("/manual")
@jwt_required()
def manual():
    principal = auth_service.current_principal()
    require(principal, Permission.ATTENDANCE_MANUAL)
    return jsonify(attendance_service.manual_entry(principal,
                                                   load_or_raise(ManualAttendanceSchema(), body())))
