"""Performance analytics endpoints."""

from flask import jsonify
from flask_jwt_extended import jwt_required

from app.core.permissions import Permission
from app.routes.common import int_param, require_any
from app.services import auth_service, performance_service
from .blueprint import bp


@bp.get("/analytics")
@jwt_required()
def analytics():
    principal = auth_service.current_principal()
    require_any(principal, Permission.PERFORMANCE_VIEW_ANY, Permission.PERFORMANCE_VIEW_DEPARTMENT)
    return jsonify(performance_service.analytics(principal, int_param("cycleId")))


@bp.get("/departments")
@jwt_required()
def by_department():
    principal = auth_service.current_principal()
    require_any(principal, Permission.PERFORMANCE_VIEW_ANY, Permission.PERFORMANCE_VIEW_DEPARTMENT)
    return jsonify(performance_service.analytics(principal, int_param("cycleId"))["byDepartment"])


@bp.get("/trend")
@jwt_required()
def trend():
    principal = auth_service.current_principal()
    require_any(principal, Permission.PERFORMANCE_VIEW_ANY, Permission.PERFORMANCE_VIEW_DEPARTMENT)
    return jsonify(performance_service.trend(principal))


@bp.get("/competencies")
@jwt_required()
def competencies():
    principal = auth_service.current_principal()
    require_any(principal, Permission.PERFORMANCE_VIEW_ANY, Permission.PERFORMANCE_VIEW_SELF)
    return jsonify(performance_service.competencies(principal, int_param("cycleId")))
