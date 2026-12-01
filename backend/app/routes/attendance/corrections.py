"""Attendance correction requests: submit, list, decide and cancel."""

from flask import jsonify
from flask_jwt_extended import jwt_required

from app.core.errors import ValidationError
from app.core.permissions import Permission
from app.models.attendance import CORRECTION_STATUSES
from app.routes.common import body, param, require, require_any
from app.schemas.base import load_or_raise
from app.schemas.self_service import CorrectionSchema, DecisionSchema
from app.services import attendance_service, auth_service
from .blueprint import bp


@bp.get("/corrections")
@jwt_required()
def list_corrections():
    principal = auth_service.current_principal()
    require_any(principal, Permission.ATTENDANCE_CLOCK_SELF, Permission.ATTENDANCE_MANUAL)
    status = param("status")
    if status and status not in CORRECTION_STATUSES:
        raise ValidationError({"status": ["Unknown status."]})
    return jsonify(attendance_service.list_corrections(principal, status))


@bp.post("/corrections")
@jwt_required()
def submit_correction():
    principal = auth_service.current_principal()
    require(principal, Permission.ATTENDANCE_CLOCK_SELF)
    payload = load_or_raise(CorrectionSchema(), body())
    return jsonify(attendance_service.submit_correction(principal, payload)), 201


@bp.post("/corrections/<int:correction_id>/decision")
@jwt_required()
def decide_correction(correction_id):
    principal = auth_service.current_principal()
    require_any(principal, Permission.ATTENDANCE_MANUAL, Permission.ATTENDANCE_VIEW_DEPARTMENT)
    payload = load_or_raise(DecisionSchema(), body())
    return jsonify(attendance_service.decide_correction(
        principal, correction_id, payload["decision"], payload.get("note")))


@bp.post("/corrections/<int:correction_id>/cancel")
@jwt_required()
def cancel_correction(correction_id):
    principal = auth_service.current_principal()
    require(principal, Permission.ATTENDANCE_CLOCK_SELF)
    return jsonify(attendance_service.cancel_correction(principal, correction_id))
