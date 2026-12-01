"""Payroll registers, trends, totals and deductions."""

from flask import jsonify
from flask_jwt_extended import jwt_required

from app.core.permissions import Permission
from app.routes.common import int_param, require
from app.services import auth_service, payroll_service
from .blueprint import _org_scope, bp


@bp.get("/runs/<period_ref>/register")
@jwt_required()
def register(period_ref):
    principal = auth_service.current_principal()
    require(principal, Permission.PAYROLL_VIEW)
    org_id = _org_scope(principal)
    if period_ref == "current":
        latest = payroll_service.list_runs(org_id, per_page=1).get("items", [])
        if not latest:
            return jsonify({"run": None, "rows": [], "totals": {"basic": 0, "allowances": 0,
                "gross": 0, "paye": 0, "nssf": 0, "sha": 0, "ahl": 0, "other": 0,
                "deductions": 0, "net": 0, "employerCost": 0}, "illustrative": False})
        period_ref = latest[0]["id"]
    result = payroll_service.get_register(org_id, period_ref)
    return jsonify({**result, "rows": [
        {**row, "basic": row.get("basic", row.get("basicSalary", 0)),
         "employeeId": row.get("employeeId", row.get("employeeNumber"))}
        for row in result["rows"]
    ]})


@bp.get("/trend")
@jwt_required()
def trend():
    principal = auth_service.current_principal()
    require(principal, Permission.PAYROLL_VIEW)
    return jsonify(payroll_service.trend(_org_scope(principal), int_param("months", 6)))


@bp.get("/current/totals")
@jwt_required()
def totals():
    principal = auth_service.current_principal()
    require(principal, Permission.PAYROLL_VIEW)
    return jsonify(payroll_service.current_totals(_org_scope(principal)))


@bp.get("/deductions")
@jwt_required()
def deductions():
    principal = auth_service.current_principal()
    require(principal, Permission.PAYROLL_VIEW)
    from app.routes.common import date_param

    return jsonify(payroll_service.deduction_config(_org_scope(principal), date_param("date")))
