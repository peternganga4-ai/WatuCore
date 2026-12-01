"""Department and position endpoints."""

from flask import jsonify
from flask_jwt_extended import jwt_required

from app.core.permissions import Permission
from app.routes.common import body, int_param, require
from app.schemas.base import load_or_raise
from app.schemas.employee import DepartmentSchema, DepartmentUpdateSchema
from app.services import employee_service
from .blueprint import _principal, bp


@bp.get("/departments")
@jwt_required()
def list_departments():
    principal = _principal()
    require(principal, Permission.ORG_VIEW)
    return jsonify(employee_service.list_departments(principal.organisation_id))


@bp.post("/departments")
@jwt_required()
def create_department():
    principal = _principal()
    require(principal, Permission.DEPARTMENT_MANAGE)
    return jsonify(employee_service.create_department(
        principal, load_or_raise(DepartmentSchema(), body()))), 201


@bp.patch("/departments/<int:department_id>")
@jwt_required()
def update_department(department_id):
    principal = _principal()
    require(principal, Permission.DEPARTMENT_MANAGE)
    payload = load_or_raise(DepartmentUpdateSchema(), body(), partial=True)
    return jsonify(employee_service.update_department(principal, department_id, payload))


@bp.get("/positions")
@jwt_required()
def list_positions():
    principal = _principal()
    require(principal, Permission.ORG_VIEW)
    return jsonify(employee_service.list_positions(principal.organisation_id,
                                                   int_param("departmentId")))
