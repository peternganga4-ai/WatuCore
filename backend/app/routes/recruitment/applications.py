"""Candidate application and pipeline endpoints."""

from flask import jsonify
from flask_jwt_extended import jwt_required

from app.core.permissions import Permission
from app.routes.common import body, int_param, param, require
from app.schemas.base import load_or_raise
from app.schemas.misc import ApplicationSchema, StageSchema
from app.services import auth_service, recruitment_service
from .blueprint import _org, bp


@bp.get("/applications")
@jwt_required()
def list_applications():
    principal = auth_service.current_principal()
    require(principal, Permission.RECRUITMENT_VIEW)
    return jsonify(recruitment_service.list_applications(
        _org(principal), job_id=int_param("jobId"), stage=param("stage"), q=param("q")))


@bp.post("/applications")
@jwt_required()
def create_application():
    """HR records a candidate who came in by email or referral."""
    principal = auth_service.current_principal()
    require(principal, Permission.RECRUITMENT_MANAGE)
    payload = load_or_raise(ApplicationSchema(), body())
    job_id = payload.pop("job_id")
    return jsonify(recruitment_service.create_application(_org(principal), job_id, payload)), 201


@bp.get("/applications/<int:application_id>")
@jwt_required()
def get_application(application_id):
    principal = auth_service.current_principal()
    require(principal, Permission.RECRUITMENT_VIEW)
    return jsonify(recruitment_service.get_application(_org(principal), application_id).to_dict())


@bp.patch("/applications/<int:application_id>")
@jwt_required()
def move_stage(application_id):
    principal = auth_service.current_principal()
    require(principal, Permission.RECRUITMENT_MANAGE)
    payload = load_or_raise(StageSchema(), body())
    return jsonify(recruitment_service.change_stage(principal, application_id,
                                                    payload["stage"], payload))


@bp.get("/applications/pipeline")
@jwt_required()
def pipeline():
    principal = auth_service.current_principal()
    require(principal, Permission.RECRUITMENT_VIEW)
    return jsonify(recruitment_service.pipeline(_org(principal), int_param("jobId")))
