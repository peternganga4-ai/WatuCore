"""Per-employee leave balances, payslips, goals and growth."""

from flask import jsonify
from flask_jwt_extended import jwt_required

from app.core.errors import ValidationError
from app.core.permissions import Permission
from app.routes.common import body, int_param, param, require, require_any
from app.schemas.base import load_or_raise
from app.services import employee_service, leave_service, payroll_service, performance_service
from .blueprint import _principal, bp


@bp.get("/employees/<employee_ref>/leave-balances")
@jwt_required()
def employee_leave_balances(employee_ref):
    principal = _principal()
    emp = employee_service.resolve_employee(principal, employee_ref)
    if emp.id != principal.employee_id:
        require_any(principal, Permission.LEAVE_VIEW_ANY, Permission.LEAVE_APPROVE)
    return jsonify(leave_service.employee_balances(principal, emp.id, int_param("year")))


@bp.get("/employees/<employee_ref>/payslips")
@jwt_required()
def employee_payslips(employee_ref):
    principal = _principal()
    emp = employee_service.resolve_employee(principal, employee_ref)
    own = emp.id == principal.employee_id
    if not own:
        require(principal, Permission.PAYROLL_VIEW)
    return jsonify(payroll_service.employee_payslips(principal.organisation_id, emp.id,
                                                    int_param("limit", 12), released_only=own))


@bp.get("/employees/<employee_ref>/payslips/<period>")
@jwt_required()
def employee_payslip(employee_ref, period):
    principal = _principal()
    emp = employee_service.resolve_employee(principal, employee_ref)
    own = emp.id == principal.employee_id
    require(principal, Permission.PAYSLIP_VIEW_SELF if own else Permission.PAYROLL_VIEW)
    return jsonify(payroll_service.employee_payslip(principal.organisation_id, emp.id, period,
                                                   released_only=own))


@bp.get("/employees/<employee_ref>/goals")
@jwt_required()
def employee_goals(employee_ref):
    principal = _principal()
    emp = employee_service.resolve_employee(principal, employee_ref)
    if emp.id != principal.employee_id:
        require(principal, Permission.PERFORMANCE_VIEW_ANY)
    return jsonify(performance_service.list_goals(principal, emp.id, param("status")))


@bp.post("/employees/<employee_ref>/goals")
@jwt_required()
def create_employee_goal(employee_ref):
    from app.schemas.misc import GoalSchema

    principal = _principal()
    emp = employee_service.resolve_employee(principal, employee_ref)
    payload = load_or_raise(GoalSchema(), body())
    payload["employee_id"] = emp.id
    return jsonify(performance_service.create_goal(principal, payload)), 201


@bp.get("/analytics/employee-growth")
@jwt_required()
def employee_growth():
    from app.services import dashboard_service

    principal = _principal()
    if not principal.organisation_id:
        raise ValidationError(message="This view belongs to an organisation workspace.")
    require(principal, Permission.ORG_VIEW)
    department_id = None if principal.has(Permission.EMPLOYEE_VIEW_ANY) else principal.department_id
    return jsonify(dashboard_service.headcount_growth(principal.organisation_id,
                                                      int_param("months", 12), department_id))
