"""Integration and system-setting endpoints."""

from flask import jsonify
from flask_jwt_extended import jwt_required

from app.core.permissions import Permission
from app.routes.common import body, require
from app.schemas.base import load_or_raise
from .blueprint import _tenant, bp


@bp.get("/integrations")
@jwt_required()
def integrations():
    principal = _tenant()
    require(principal, Permission.SETTINGS_MANAGE)
    from app.services.platform_service import list_integrations
    return jsonify(list_integrations(principal.organisation_id))


@bp.patch("/integrations/<key>")
@jwt_required()
def update_integration(key):
    principal = _tenant()
    require(principal, Permission.SETTINGS_MANAGE)
    from app.schemas.admin import IntegrationUpdateSchema
    from app.services.platform_service import toggle_integration
    payload = load_or_raise(IntegrationUpdateSchema(), body())
    return jsonify(toggle_integration(principal.organisation_id, key, payload["connected"],
                                      principal.user, payload.get("config")))


@bp.get("/system")
@jwt_required()
def list_system_settings():
    principal = _tenant()
    require(principal, Permission.SETTINGS_MANAGE)
    from app.services.platform_service import list_settings
    return jsonify(list_settings(principal.organisation_id))


@bp.put("/system")
@jwt_required()
def upsert_system_setting():
    principal = _tenant()
    require(principal, Permission.SETTINGS_MANAGE)
    from app.schemas.admin import SystemSettingSchema
    from app.services.platform_service import upsert_setting
    return jsonify(upsert_setting(principal.organisation_id,
                                  load_or_raise(SystemSettingSchema(), body()), principal.user))
