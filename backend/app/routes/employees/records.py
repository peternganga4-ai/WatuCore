"""Employee record endpoints: list, create, read, update, deactivate, delete."""

from flask import jsonify
from flask_jwt_extended import jwt_required

from app.core.permissions import Permission
from app.routes.common import body, int_param, pagination, param, require, require_any
from app.schemas.base import load_or_raise
from app.schemas.employee import DeactivateSchema, EmployeeCreateSchema, EmployeeUpdateSchema
from app.services import employee_service
from app.services.employee_self_service import self_edit_payload
from .blueprint import _principal, bp


@bp.get("/employees")
@jwt_required()
def list_employees():
    principal = _principal()
    require_any(principal, Permission.EMPLOYEE_VIEW_ANY, Permission.EMPLOYEE_VIEW_DEPARTMENT)
    p = pagination()
    return jsonify(employee_service.list_employees(
        principal,
        page=p["page"], per_page=p["per_page"], q=p.get("q"),
        department_id=int_param("departmentId") or int_param("department_id"),
        status=param("status"),
        employment_type=param("employmentType") or param("employment_type"),
        sort=param("sort", "name"),
        direction=param("direction", "asc"),
    ))


@bp.post("/employees")
@jwt_required()
def create_employee():
    principal = _principal()
    require(principal, Permission.EMPLOYEE_CREATE)
    payload = load_or_raise(EmployeeCreateSchema(), body())
    return jsonify(employee_service.create_employee(principal, payload)), 201


@bp.get("/employees/<employee_ref>")
@jwt_required()
def get_employee(employee_ref):
    principal = _principal()
    emp = employee_service.resolve_employee(principal, employee_ref)
    return jsonify(employee_service.employee_profile(principal, emp.id))


@bp.patch("/employees/<employee_ref>")
@jwt_required()
def update_employee(employee_ref):
    principal = _principal()
    emp = employee_service.resolve_employee(principal, employee_ref)
    self_edit = emp.id == principal.employee_id
    if self_edit:
        # Self-service is limited to contact details; see employee_self_service.
        payload = load_or_raise(EmployeeUpdateSchema(), body(), partial=True)
        payload = self_edit_payload(emp, payload,
                                    is_hr=principal.has(Permission.EMPLOYEE_UPDATE))
    else:
        require(principal, Permission.EMPLOYEE_UPDATE)
        payload = load_or_raise(EmployeeUpdateSchema(), body(), partial=True)
    return jsonify(employee_service.update_employee(principal, emp.id, payload))


@bp.post("/employees/<employee_ref>/deactivate")
@jwt_required()
def deactivate_employee(employee_ref):
    principal = _principal()
    require(principal, Permission.EMPLOYEE_DEACTIVATE)
    emp = employee_service.resolve_employee(principal, employee_ref)
    payload = load_or_raise(DeactivateSchema(), body())
    return jsonify(employee_service.deactivate_employee(principal, emp.id, payload))


@bp.delete("/employees/<employee_ref>")
@jwt_required()
def delete_employee(employee_ref):
    principal = _principal()
    require(principal, Permission.EMPLOYEE_DEACTIVATE)
    emp = employee_service.resolve_employee(principal, employee_ref)
    payload = load_or_raise(DeactivateSchema(), body())
    return jsonify(employee_service.deactivate_employee(principal, emp.id, payload))
