from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required

from app.core.permissions import Permission
from app.routes.common import body, int_param, pagination, param, require
from app.schemas.admin import UserInviteSchema, UserPasswordResetSchema
from app.schemas.base import load_or_raise
from app.services import admin_service, auth_service

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.get("/users")
@jwt_required()
def users():
    principal = auth_service.current_principal()
    require(principal, Permission.USER_MANAGE)
    return jsonify(admin_service.list_users(principal, q=param("q"), role=param("role"), status=param("status")))


@bp.post("/users")
@jwt_required()
def invite_user():
    principal = auth_service.current_principal()
    require(principal, Permission.USER_MANAGE)
    return jsonify(admin_service.invite_user(principal, load_or_raise(UserInviteSchema(), body()))), 201


@bp.patch("/users/<int:user_id>")
@jwt_required()
def update_user(user_id):
    from app.schemas.auth import UserUpdateSchema

    principal = auth_service.current_principal()
    require(principal, Permission.USER_MANAGE)
    return jsonify(admin_service.update_user(principal, user_id, load_or_raise(UserUpdateSchema(), body(), partial=True)))


@bp.post("/users/<int:user_id>/reset-password")
@jwt_required()
def reset_password(user_id):
    principal = auth_service.current_principal()
    require(principal, Permission.USER_MANAGE)
    return jsonify(admin_service.reset_user_password(principal, user_id, load_or_raise(UserPasswordResetSchema(), body())))


@bp.delete("/users/<int:user_id>")
@jwt_required()
def deactivate_user(user_id):
    principal = auth_service.current_principal()
    require(principal, Permission.USER_MANAGE)
    return jsonify(admin_service.deactivate_user(principal, user_id))


@bp.get("/roles")
@jwt_required()
def roles():
    principal = auth_service.current_principal()
    require(principal, Permission.USER_MANAGE)
    return jsonify(admin_service.list_roles(principal))


@bp.get("/integrations")
@jwt_required()
def integrations():
    principal = auth_service.current_principal()
    require(principal, Permission.SETTINGS_MANAGE)
    if principal.organisation_id is None:
        return jsonify([])
    from app.services.platform_service import list_integrations
    return jsonify(list_integrations(principal.organisation_id))


@bp.get("/audit-logs")
@jwt_required()
def audit_logs():
    principal = auth_service.current_principal()
    require(principal, Permission.AUDIT_VIEW)
    p = pagination()
    return jsonify(admin_service.audit_logs(principal, page=p["page"], per_page=p["per_page"],
                                            action=param("action"), actor_id=int_param("actorId"), q=p.get("q")))


@bp.get("/audit-summary")
@jwt_required()
def audit_summary():
    principal = auth_service.current_principal()
    require(principal, Permission.AUDIT_VIEW)
    return jsonify(admin_service.audit_summary(principal))
