"""Organisation profile and preferences endpoints."""

from flask import jsonify
from flask_jwt_extended import jwt_required

from app.core.permissions import Permission
from app.extensions import db
from app.routes.common import body, require
from app.schemas.base import load_or_raise
from app.schemas.misc import OrganisationProfileSchema, OrganisationSettingsSchema
from app.services.audit_service import audit
from .blueprint import _tenant, bp


@bp.get("/organisation")
@jwt_required()
def get_organisation():
    principal = _tenant()
    require(principal, Permission.ORG_VIEW)
    return jsonify(principal.user.organisation.to_dict())


@bp.patch("/organisation")
@jwt_required()
def update_organisation():
    principal = _tenant()
    require(principal, Permission.ORG_MANAGE)
    payload = load_or_raise(OrganisationProfileSchema(), body(), partial=True)
    organisation = principal.user.organisation
    for key, value in payload.items():
        setattr(organisation, key, value)
    audit("organisation.updated", actor=principal.user, resource_type="organisation",
          resource_id=organisation.id, summary="Organisation profile updated",
          organisation_id=organisation.id)
    db.session.commit()
    return jsonify(organisation.to_dict())


@bp.get("/organisation/preferences")
@jwt_required()
def get_organisation_preferences():
    principal = _tenant()
    require(principal, Permission.ORG_VIEW)
    return jsonify(principal.user.organisation.settings or {})


@bp.patch("/organisation/preferences")
@jwt_required()
def update_organisation_preferences():
    principal = _tenant()
    require(principal, Permission.SETTINGS_MANAGE)
    payload = load_or_raise(OrganisationSettingsSchema(), body(), partial=True)
    organisation = principal.user.organisation
    organisation.patch_settings(payload)
    audit("settings.updated", actor=principal.user, resource_type="organisation",
          resource_id=organisation.id, summary="Organisation preferences updated",
          organisation_id=organisation.id)
    db.session.commit()
    return jsonify(organisation.settings)
