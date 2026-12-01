"""Profile change requests and profile photos."""

from flask import jsonify, request
from flask_jwt_extended import jwt_required

from app.core.errors import ValidationError
from app.core.permissions import Permission
from app.models.employee import CHANGE_REQUEST_STATUSES
from app.routes.common import body, param, require
from app.schemas.base import load_or_raise
from app.schemas.self_service import ChangeRequestSchema, DecisionSchema
from app.services import employee_service
from app.services.employee_service import photo
from .blueprint import _principal, bp


def _member():
    principal = _principal()
    require(principal, Permission.ORG_VIEW)
    return principal


@bp.get("/profile-change-requests/fields")
@jwt_required()
def change_request_fields():
    _member()
    return jsonify(sorted(employee_service.APPROVAL_FIELDS))


@bp.get("/profile-change-requests")
@jwt_required()
def list_change_requests():
    status = param("status")
    if status and status not in CHANGE_REQUEST_STATUSES:
        raise ValidationError({"status": ["Unknown status."]})
    return jsonify(employee_service.list_change_requests(_member(), status))


@bp.post("/profile-change-requests")
@jwt_required()
def request_change():
    payload = load_or_raise(ChangeRequestSchema(), body())
    return jsonify(employee_service.request_change(_member(), payload)), 201


@bp.post("/profile-change-requests/<int:request_id>/decision")
@jwt_required()
def decide_change(request_id):
    payload = load_or_raise(DecisionSchema(), body())
    return jsonify(employee_service.decide_change(
        _member(), request_id, payload["decision"], payload.get("note")))


@bp.post("/profile-change-requests/<int:request_id>/cancel")
@jwt_required()
def cancel_change(request_id):
    return jsonify(employee_service.cancel_change(_member(), request_id))


@bp.get("/employees/<employee_ref>/photo")
@jwt_required()
def get_photo(employee_ref):
    return photo.photo_response(_member(), employee_ref)


@bp.put("/employees/<employee_ref>/photo")
@jwt_required()
def set_photo(employee_ref):
    return jsonify(photo.set_photo(_member(), employee_ref, request.files.get("file")))


@bp.delete("/employees/<employee_ref>/photo")
@jwt_required()
def remove_photo(employee_ref):
    return jsonify(photo.remove_photo(_member(), employee_ref))
