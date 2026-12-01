"""Interview endpoints."""

from flask import jsonify
from flask_jwt_extended import jwt_required

from app.core.permissions import Permission
from app.routes.common import body, int_param, require
from app.schemas.base import load_or_raise
from app.schemas.misc import InterviewSchema, InterviewUpdateSchema
from app.services import auth_service, recruitment_service
from .blueprint import _org, bp


@bp.get("/interviews")
@jwt_required()
def list_interviews():
    principal = auth_service.current_principal()
    require(principal, Permission.RECRUITMENT_VIEW)
    return jsonify(recruitment_service.list_interviews(_org(principal),
                                                       upcoming_only=bool(int_param("upcoming"))))


@bp.get("/interviews/upcoming")
@jwt_required()
def upcoming_interviews():
    principal = auth_service.current_principal()
    require(principal, Permission.RECRUITMENT_VIEW)
    return jsonify(recruitment_service.upcoming_interviews(_org(principal),
                                                           int_param("days", 7)))


@bp.post("/interviews")
@jwt_required()
def create_interview():
    principal = auth_service.current_principal()
    require(principal, Permission.RECRUITMENT_MANAGE)
    payload = load_or_raise(InterviewSchema(), body())
    application_id = payload.pop("application_id")
    return jsonify(recruitment_service.create_interview(principal, application_id, payload)), 201


@bp.patch("/interviews/<int:interview_id>")
@jwt_required()
def update_interview(interview_id):
    principal = auth_service.current_principal()
    require(principal, Permission.RECRUITMENT_MANAGE)
    payload = load_or_raise(InterviewUpdateSchema(), body(), partial=True)
    return jsonify(recruitment_service.update_interview(principal, interview_id, payload))
