"""Payroll run lifecycle: create, read, submit, approve, mark paid."""

from flask import jsonify
from flask_jwt_extended import jwt_required

from app.core.permissions import Permission
from app.routes.common import body, pagination, param, require
from app.schemas.base import load_or_raise
from app.schemas.payroll import PayrollRunSchema, RunStatusSchema
from app.services import auth_service, payroll_service
from .blueprint import _org_scope, bp


@bp.get("/runs")
@jwt_required()
def list_runs():
    principal = auth_service.current_principal()
    require(principal, Permission.PAYROLL_VIEW)
    p = pagination()
    return jsonify(payroll_service.list_runs(_org_scope(principal), status=param("status"),
                                             page=p["page"], per_page=p["per_page"]))


@bp.post("/runs")
@jwt_required()
def create_run():
    principal = auth_service.current_principal()
    require(principal, Permission.PAYROLL_RUN)
    payload = load_or_raise(PayrollRunSchema(), body())
    return jsonify(payroll_service.create_run(_org_scope(principal), payload,
                                              principal.user)), 201


@bp.get("/runs/<period_ref>")
@jwt_required()
def get_run(period_ref):
    principal = auth_service.current_principal()
    require(principal, Permission.PAYROLL_VIEW)
    run = payroll_service.find_run(_org_scope(principal), period_ref)
    return jsonify(run.to_dict())


@bp.patch("/runs/<int:run_id>")
@jwt_required()
def change_status(run_id):
    principal = auth_service.current_principal()
    payload = load_or_raise(RunStatusSchema(), body())
    status = payload.get("status")
    if status in ("Approved", "Paid", "Cancelled"):
        require(principal, Permission.PAYROLL_APPROVE)
    require(principal, Permission.PAYROLL_RUN)
    return jsonify(payroll_service.change_status(_org_scope(principal), run_id, status,
                                                 principal.user))


@bp.post("/runs/<int:run_id>/approve")
@jwt_required()
def approve(run_id):
    principal = auth_service.current_principal()
    require(principal, Permission.PAYROLL_APPROVE)
    return jsonify(payroll_service.change_status(_org_scope(principal), run_id,
                                                 "Approved", principal.user))


@bp.post("/runs/<int:run_id>/mark-paid")
@jwt_required()
def mark_paid(run_id):
    principal = auth_service.current_principal()
    require(principal, Permission.PAYROLL_APPROVE)
    return jsonify(payroll_service.change_status(_org_scope(principal), run_id,
                                                 "Paid", principal.user))
