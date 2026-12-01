"""Job posting endpoints."""

from flask import jsonify
from flask_jwt_extended import jwt_required

from app.core.permissions import Permission
from app.routes.common import body, int_param, param, require
from app.schemas.base import load_or_raise
from app.schemas.misc import JobSchema, JobUpdateSchema
from app.services import auth_service, recruitment_service
from .blueprint import _org, bp


@bp.get("/jobs")
@jwt_required()
def list_jobs():
    principal = auth_service.current_principal()
    require(principal, Permission.RECRUITMENT_VIEW)
    return jsonify(recruitment_service.list_jobs(_org(principal), status=param("status"),
                                                 q=param("q"),
                                                 department_id=int_param("departmentId")))


@bp.post("/jobs")
@jwt_required()
def create_job():
    principal = auth_service.current_principal()
    require(principal, Permission.RECRUITMENT_MANAGE)
    return jsonify(recruitment_service.create_job(
        principal, load_or_raise(JobSchema(), body()))), 201


@bp.get("/jobs/<int:job_id>")
@jwt_required()
def get_job(job_id):
    principal = auth_service.current_principal()
    require(principal, Permission.RECRUITMENT_VIEW)
    return jsonify(recruitment_service.get_job(_org(principal), job_id).to_dict())


@bp.patch("/jobs/<int:job_id>")
@jwt_required()
def update_job(job_id):
    principal = auth_service.current_principal()
    require(principal, Permission.RECRUITMENT_MANAGE)
    payload = load_or_raise(JobUpdateSchema(), body(), partial=True)
    return jsonify(recruitment_service.update_job(principal, job_id, payload))


@bp.delete("/jobs/<int:job_id>")
@jwt_required()
def delete_job(job_id):
    principal = auth_service.current_principal()
    require(principal, Permission.RECRUITMENT_MANAGE)
    return jsonify(recruitment_service.delete_job(principal, job_id))
