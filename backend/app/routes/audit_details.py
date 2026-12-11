"""Admin route for one company audit entry with its allow-listed details."""

from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required

from app.core.permissions import Permission
from app.routes.common import require
from app.services import auth_service
from app.services.audit_details import audit_log_detail

bp = Blueprint("audit_details", __name__, url_prefix="/admin")


@bp.get("/audit-logs/<int:log_id>")
@jwt_required()
def audit_log(log_id):
    principal = auth_service.current_principal()
    require(principal, Permission.AUDIT_VIEW)
    return jsonify(audit_log_detail(principal, log_id))
