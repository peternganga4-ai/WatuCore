"""Admin routes for employee linking and invitation lifecycle (tenant user management)."""

from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required

from app.core.permissions import Permission
from app.core.role_delegation import require_tenant_context
from app.routes.common import require
from app.services import auth_service
from app.services.invitation_admin import resend_invitation
from app.services.linkable_employees import list_linkable_employees

bp = Blueprint("user_links", __name__, url_prefix="/admin")


@bp.get("/linkable-employees")
@jwt_required()
def linkable_employees():
    principal = auth_service.current_principal()
    require(principal, Permission.USER_MANAGE)
    return jsonify(list_linkable_employees(require_tenant_context(principal)))


@bp.post("/users/<int:user_id>/resend-invitation")
@jwt_required()
def resend(user_id):
    principal = auth_service.current_principal()
    require(principal, Permission.USER_MANAGE)
    return jsonify(resend_invitation(principal, user_id))
