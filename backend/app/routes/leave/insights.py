"""Leave usage, trends, calendar and who is away today."""

from flask import jsonify
from flask_jwt_extended import jwt_required

from app.core.permissions import Permission
from app.routes.common import int_param, require, require_any
from app.services import auth_service, leave_service
from .blueprint import bp


@bp.get("/leave/usage")
@jwt_required()
def usage():
    principal = auth_service.current_principal()
    require_any(principal, Permission.LEAVE_VIEW_ANY, Permission.LEAVE_APPROVE,
                Permission.LEAVE_VIEW_DEPARTMENT, Permission.LEAVE_APPLY_SELF)
    return jsonify(leave_service.monthly_usage(principal, int_param("year")))


@bp.get("/leave/trend")
@jwt_required()
def trend():
    principal = auth_service.current_principal()
    require_any(principal, Permission.LEAVE_VIEW_ANY, Permission.LEAVE_VIEW_DEPARTMENT,
                Permission.LEAVE_APPROVE)
    if not principal.has_any(Permission.LEAVE_VIEW_ANY, Permission.LEAVE_VIEW_DEPARTMENT):
        return jsonify([])
    return jsonify(leave_service.trend(principal, int_param("year")))


@bp.get("/leave/calendar")
@jwt_required()
def calendar():
    principal = auth_service.current_principal()
    require(principal, Permission.LEAVE_APPLY_SELF)
    return jsonify(leave_service.calendar(principal, int_param("month"), int_param("year")))


@bp.get("/leave/team-today")
@jwt_required()
def team_today():
    principal = auth_service.current_principal()
    require_any(principal, Permission.LEAVE_VIEW_ANY, Permission.LEAVE_VIEW_DEPARTMENT,
                Permission.LEAVE_APPROVE)
    return jsonify(leave_service.team_on_leave_today(principal))
