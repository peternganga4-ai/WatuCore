"""Leave request endpoints: list, apply, review queue, decide, cancel."""

from flask import jsonify
from flask_jwt_extended import jwt_required

from app.core.errors import ValidationError
from app.core.permissions import Permission
from app.routes.common import body, int_param, pagination, param, require, require_any
from app.schemas.base import load_or_raise
from app.schemas.operations import LeaveDecisionSchema, LeaveRequestSchema
from app.services import auth_service, leave_service
from .blueprint import bp


def _decision_word(value: str) -> str:
    """The UI sends 'Approved'/'Rejected'; the service takes a verb."""
    value = (value or "").strip().lower()
    if value in ("approved", "approve", "accept", "accepted"):
        return "approve"
    if value in ("rejected", "reject", "decline", "declined"):
        return "reject"
    raise ValidationError({"decision": ["Decision must be Approved or Rejected."]})


@bp.get("/leave-requests")
@jwt_required()
def list_requests():
    principal = auth_service.current_principal()
    p = pagination()
    return jsonify(leave_service.list_requests(
        principal,
        scope=param("scope", "mine"),
        status=param("status"),
        year=int_param("year"),
        employee_ref=param("employeeRef") or param("employeeId"),
        page=p["page"], per_page=p["per_page"],
    ))


@bp.post("/leave-requests")
@jwt_required()
def apply_leave():
    principal = auth_service.current_principal()
    require(principal, Permission.LEAVE_APPLY_SELF)
    payload = load_or_raise(LeaveRequestSchema(), body())
    return jsonify(leave_service.apply_leave(principal, payload)), 201


@bp.get("/leave-requests/pending")
@jwt_required()
def pending():
    principal = auth_service.current_principal()
    require_any(principal, Permission.LEAVE_APPROVE, Permission.LEAVE_MANAGE,
                Permission.LEAVE_VIEW_ANY, Permission.LEAVE_VIEW_DEPARTMENT)
    return jsonify(leave_service.pending_for(principal))


@bp.get("/leave-requests/<int:request_id>")
@jwt_required()
def get_request(request_id):
    principal = auth_service.current_principal()
    row = leave_service.get_request(principal, request_id)
    return jsonify(row.to_dict())


@bp.patch("/leave-requests/<int:request_id>")
@jwt_required()
def decide(request_id):
    principal = auth_service.current_principal()
    require(principal, Permission.LEAVE_APPROVE)
    payload = load_or_raise(LeaveDecisionSchema(), body())
    decision = _decision_word(payload["decision"])
    return jsonify(leave_service.decide(principal, request_id, decision, payload.get("comment")))


@bp.delete("/leave-requests/<int:request_id>")
@jwt_required()
def cancel(request_id):
    principal = auth_service.current_principal()
    require(principal, Permission.LEAVE_APPLY_SELF)
    return jsonify(leave_service.cancel_leave(principal, request_id))
