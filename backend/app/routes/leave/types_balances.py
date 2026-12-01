"""Leave types and the caller's balances."""

from flask import jsonify
from flask_jwt_extended import jwt_required

from app.core.permissions import Permission
from app.routes.common import body, int_param, require
from app.schemas.base import load_or_raise
from app.schemas.operations import LeaveTypeSchema
from app.services import auth_service, leave_service
from .blueprint import bp


@bp.get("/leave-balances")
@jwt_required()
def my_balances():
    principal = auth_service.current_principal()
    if not principal.employee_id:
        return jsonify([])
    return jsonify(leave_service.employee_balances(principal, year=int_param("year")))


@bp.get("/leave-types")
@jwt_required()
def list_types():
    principal = auth_service.current_principal()
    include_inactive = bool(int_param("includeInactive"))
    if include_inactive:
        require(principal, Permission.LEAVE_MANAGE_TYPES)
    return jsonify(leave_service.list_leave_types(principal.organisation_id,
                                                  active_only=not include_inactive))


@bp.post("/leave-types")
@jwt_required()
def create_type():
    principal = auth_service.current_principal()
    require(principal, Permission.LEAVE_MANAGE_TYPES)
    return jsonify(leave_service.create_leave_type(
        principal, load_or_raise(LeaveTypeSchema(), body()))), 201


@bp.patch("/leave-types/<int:type_id>")
@jwt_required()
def update_type(type_id):
    from app.schemas.operations import LeaveTypeUpdateSchema

    principal = auth_service.current_principal()
    require(principal, Permission.LEAVE_MANAGE_TYPES)
    payload = load_or_raise(LeaveTypeUpdateSchema(), body(), partial=True)
    return jsonify(leave_service.update_leave_type(principal, type_id, payload))
