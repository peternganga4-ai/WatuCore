"""Statutory schemes and the caller's own payslips."""

from flask import jsonify
from flask_jwt_extended import jwt_required

from app.core.permissions import Permission
from app.routes.common import body, int_param, require
from app.schemas.base import load_or_raise
from app.schemas.payroll import StatutorySchemeSchema
from app.services import auth_service, payroll_service
from .blueprint import _org_scope, bp


@bp.get("/schemes")
@jwt_required()
def list_schemes():
    principal = auth_service.current_principal()
    require(principal, Permission.PAYROLL_CONFIGURE)
    return jsonify(payroll_service.list_schemes(_org_scope(principal)))


@bp.post("/schemes")
@jwt_required()
def create_scheme():
    principal = auth_service.current_principal()
    require(principal, Permission.PAYROLL_CONFIGURE)
    payload = load_or_raise(StatutorySchemeSchema(), body())
    return jsonify(payroll_service.upsert_scheme(_org_scope(principal), payload,
                                                 principal.user)), 201


@bp.get("/me")
@jwt_required()
def my_payslips():
    principal = auth_service.current_principal()
    require(principal, Permission.PAYSLIP_VIEW_SELF)
    if not principal.employee_id:
        return jsonify([])
    return jsonify(payroll_service.employee_payslips(_org_scope(principal), principal.employee_id,
                                                    int_param("limit", 12), released_only=True))


@bp.get("/me/<period>")
@jwt_required()
def my_payslip(period):
    principal = auth_service.current_principal()
    require(principal, Permission.PAYSLIP_VIEW_SELF)
    if not principal.employee_id:
        return jsonify({"message": "Your account is not linked to an employee record."}), 404
    return jsonify(payroll_service.employee_payslip(_org_scope(principal), principal.employee_id,
                                                   period, released_only=True))
