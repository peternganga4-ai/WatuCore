"""Document categories and HR document requests."""

from flask import jsonify
from flask_jwt_extended import jwt_required

from app.core.permissions import Permission
from app.routes.common import body, param, require
from app.schemas.base import load_or_raise
from app.schemas.self_service import DocumentCategorySchema, DocumentRequestSchema
from app.services import document_service
from .blueprint import _principal, bp


@bp.get("/document-categories")
@jwt_required()
def list_categories():
    return jsonify(document_service.list_categories(_principal()))


@bp.post("/document-categories")
@jwt_required()
def create_category():
    principal = _principal()
    require(principal, Permission.DOCUMENT_MANAGE)
    payload = load_or_raise(DocumentCategorySchema(), body())
    return jsonify(document_service.save_category(principal, payload)), 201


@bp.patch("/document-categories/<int:category_id>")
@jwt_required()
def update_category(category_id):
    principal = _principal()
    require(principal, Permission.DOCUMENT_MANAGE)
    payload = load_or_raise(DocumentCategorySchema(), body(), partial=True)
    return jsonify(document_service.save_category(principal, payload, category_id))


@bp.get("/document-requests")
@jwt_required()
def list_requests():
    """?employeeRef= (HR only) and ?open=1 for requests still awaiting a document."""
    return jsonify(document_service.list_requests(
        _principal(), employee_ref=param("employeeRef"), open_only=param("open") == "1"))


@bp.post("/document-requests")
@jwt_required()
def create_request():
    payload = load_or_raise(DocumentRequestSchema(), body())
    return jsonify(document_service.request_document(_principal(), payload)), 201


@bp.post("/document-requests/<int:request_id>/cancel")
@jwt_required()
def cancel_request(request_id):
    return jsonify(document_service.cancel_request(_principal(), request_id))
