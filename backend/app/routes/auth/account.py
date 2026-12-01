"""The signed-in user's own account."""

from flask import jsonify
from flask_jwt_extended import jwt_required

from app.core.permissions import ROLE_LABELS, permissions_for
from app.routes.common import body
from app.schemas.auth import ChangePasswordSchema, ProfileUpdateSchema
from app.schemas.base import load_or_raise
from app.services import auth_service
from .blueprint import bp


@bp.get("/me")
@jwt_required()
def me():
    principal = auth_service.current_principal()
    data = principal.user.to_dict()
    emp = principal.employee
    data["employee"] = emp.to_dict(include_salary=False, summary=True) if emp else None
    if emp:
        # Keep the established top-level self-service fields while the richer
        # employee payload remains scoped to this authenticated account.
        data["employeeId"] = emp.employee_number
        data["employeeRef"] = emp.id
        data["department"] = emp.department_name
        data["position"] = emp.position_title or (emp.position.title if emp.position else None)
    data["permissions"] = sorted(p.value for p in permissions_for(principal.role))
    data["roleLabel"] = ROLE_LABELS.get(principal.role, principal.role.replace("_", " ").title())
    return jsonify(data)


@bp.patch("/me")
@jwt_required()
def update_me():
    principal = auth_service.current_principal()
    payload = load_or_raise(ProfileUpdateSchema(), body(), partial=True)
    return jsonify(auth_service.update_profile(principal.user, payload))


@bp.post("/change-password")
@jwt_required()
def change_password():
    principal = auth_service.current_principal()
    payload = load_or_raise(ChangePasswordSchema(), body())
    return jsonify(auth_service.change_password(principal.user, payload))


@bp.get("/permissions")
@jwt_required()
def permissions():
    from app.core.permissions import Role

    principal = auth_service.current_principal()
    return jsonify({
        "role": principal.role,
        "roles": [{"key": r, "name": ROLE_LABELS.get(r, r)} for r in Role.values()],
        "permissions": sorted(p.value for p in permissions_for(principal.role)),
    })
