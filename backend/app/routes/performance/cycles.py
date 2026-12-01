"""Review cycle endpoints."""

from flask import jsonify
from flask_jwt_extended import jwt_required

from app.core.permissions import Permission
from app.routes.common import body, require, require_any
from app.schemas.base import load_or_raise
from app.schemas.misc import CycleSchema
from app.services import auth_service, performance_service
from .blueprint import _org, bp


@bp.get("/cycles")
@jwt_required()
def list_cycles():
    principal = auth_service.current_principal()
    require_any(principal, Permission.PERFORMANCE_VIEW_ANY, Permission.PERFORMANCE_VIEW_SELF)
    return jsonify(performance_service.list_cycles(_org(principal)))


@bp.post("/cycles")
@jwt_required()
def create_cycle():
    principal = auth_service.current_principal()
    require(principal, Permission.PERFORMANCE_MANAGE)
    return jsonify(performance_service.create_cycle(
        principal, load_or_raise(CycleSchema(), body()))), 201


@bp.post("/cycles/<int:cycle_id>/launch")
@jwt_required()
def launch_cycle(cycle_id):
    principal = auth_service.current_principal()
    require(principal, Permission.PERFORMANCE_MANAGE)
    return jsonify(performance_service.launch_cycle(principal, cycle_id))
