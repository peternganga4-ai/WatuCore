from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required

from app.core.errors import ValidationError
from app.core.permissions import Permission, Role
from app.routes.common import body, int_param, param, require
from app.schemas.admin import OrganisationStatusSchema, SubscriptionSchema
from app.schemas.base import load_or_raise
from app.services import auth_service, platform_service

bp = Blueprint("platform", __name__, url_prefix="/platform")


def _platform_principal():
    principal = auth_service.current_principal()
    if principal.role != Role.SUPER_ADMIN.value:
        require(principal, Permission.PLATFORM_MANAGE)
    if not principal.is_platform_user:
        raise ValidationError(message="This operation is only available to platform administrators.")
    return principal


@bp.get("/tenants")
@jwt_required()
def tenants():
    _platform_principal()
    return jsonify(platform_service.list_organisations(q=param("q"), status=param("status"))["items"])


@bp.get("/stats")
@jwt_required()
def stats():
    _platform_principal()
    metrics = platform_service.platform_metrics()
    return jsonify({**metrics, "tenants": metrics["organisations"],
                    "activeTenants": metrics["activeCustomers"],
                    "totalEmployees": metrics["employees"]})


@bp.get("/revenue")
@jwt_required()
def revenue():
    _platform_principal()
    return jsonify(platform_service.revenue_trend(int_param("months", 12)))


@bp.get("/plans")
@jwt_required()
def plans():
    _platform_principal()
    return jsonify(platform_service.list_plans())


@bp.get("/tenants/<int:organisation_id>")
@jwt_required()
def tenant(organisation_id):
    _platform_principal()
    return jsonify(platform_service.get_organisation(organisation_id).to_dict(platform=True))


@bp.patch("/tenants/<int:organisation_id>/status")
@jwt_required()
def tenant_status(organisation_id):
    p = _platform_principal()
    payload = load_or_raise(OrganisationStatusSchema(), body())
    return jsonify(platform_service.set_organisation_status(organisation_id, payload["status"], p.user))


@bp.post("/tenants/<int:organisation_id>/subscription")
@jwt_required()
def subscribe(organisation_id):
    p = _platform_principal()
    payload = load_or_raise(SubscriptionSchema(), body())
    return jsonify(platform_service.subscribe(organisation_id, payload["plan"], payload["seats"], p.user))


@bp.get("/audit-logs")
@jwt_required()
def audit_logs():
    _platform_principal()
    from app.services.audit_service import list_platform_audit_logs
    return jsonify(list_platform_audit_logs(page=int_param("page", 1), per_page=int_param("perPage", 50))["items"])
