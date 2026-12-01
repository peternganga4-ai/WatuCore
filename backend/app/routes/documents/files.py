"""Listing, uploading, downloading, reviewing and removing employee documents."""

from flask import jsonify, request
from flask_jwt_extended import jwt_required

from app.routes.common import body
from app.schemas.base import load_or_raise
from app.schemas.self_service import DecisionSchema
from app.services import document_service
from .blueprint import _principal, bp


@bp.get("/employees/<employee_ref>/documents")
@jwt_required()
def list_documents(employee_ref):
    return jsonify(document_service.list_documents(_principal(), employee_ref))


@bp.post("/employees/<employee_ref>/documents")
@jwt_required()
def upload_document(employee_ref):
    """Multipart upload: `file` plus categoryId, optional title, requestId, replaces."""
    result = document_service.upload_document(_principal(), employee_ref,
                                              request.files.get("file"), request.form.to_dict())
    return jsonify(result), 201


@bp.get("/documents/<int:document_id>/download")
@jwt_required()
def download_document(document_id):
    return document_service.document_download(_principal(), document_id)


@bp.post("/documents/<int:document_id>/review")
@jwt_required()
def review_document(document_id):
    payload = load_or_raise(DecisionSchema(), body())
    return jsonify(document_service.review_document(
        _principal(), document_id, payload["decision"], payload.get("note")))


@bp.delete("/documents/<int:document_id>")
@jwt_required()
def remove_document(document_id):
    return jsonify(document_service.remove_document(_principal(), document_id))
