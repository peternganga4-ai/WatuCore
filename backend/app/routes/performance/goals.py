"""Goal endpoints."""

from flask import jsonify
from flask_jwt_extended import jwt_required

from app.core.permissions import Permission
from app.routes.common import body, param, require_any
from app.schemas.base import load_or_raise
from app.schemas.misc import GoalSchema
from app.services import auth_service, performance_service
from .blueprint import bp


@bp.get("/goals")
@jwt_required()
def list_goals():
    principal = auth_service.current_principal()
    require_any(principal, Permission.PERFORMANCE_VIEW_ANY, Permission.PERFORMANCE_VIEW_SELF)
    return jsonify(performance_service.list_goals(principal, param("employeeRef"),
                                                  param("status")))


@bp.post("/goals")
@jwt_required()
def create_goal():
    principal = auth_service.current_principal()
    require_any(principal, Permission.PERFORMANCE_VIEW_SELF, Permission.PERFORMANCE_MANAGE)
    return jsonify(performance_service.create_goal(
        principal, load_or_raise(GoalSchema(), body()))), 201


@bp.patch("/goals/<int:goal_id>")
@jwt_required()
def update_goal(goal_id):
    principal = auth_service.current_principal()
    payload = load_or_raise(GoalSchema(), body(), partial=True)
    return jsonify(performance_service.update_goal(principal, goal_id, payload))


@bp.delete("/goals/<int:goal_id>")
@jwt_required()
def delete_goal(goal_id):
    principal = auth_service.current_principal()
    return jsonify(performance_service.delete_goal(principal, goal_id))
