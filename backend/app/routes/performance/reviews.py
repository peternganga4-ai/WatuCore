"""Performance review endpoints."""

from flask import jsonify
from flask_jwt_extended import jwt_required

from app.core.errors import ValidationError
from app.core.permissions import Permission
from app.routes.common import body, int_param, param, require, require_any
from app.schemas.base import load_or_raise
from app.schemas.misc import ReviewSchema, ReviewUpdateSchema
from app.services import auth_service, employee_service, performance_service
from .blueprint import bp


@bp.get("/reviews")
@jwt_required()
def list_reviews():
    principal = auth_service.current_principal()
    require_any(principal, Permission.PERFORMANCE_VIEW_ANY, Permission.PERFORMANCE_VIEW_SELF,
                Permission.PERFORMANCE_VIEW_DEPARTMENT, Permission.PERFORMANCE_REVIEW)
    return jsonify(performance_service.list_reviews(
        principal,
        cycle_id=int_param("cycleId"),
        status=param("status"),
        employee_ref=param("employeeRef") or param("employeeId"),
        scope=param("scope", "all"),
    ))


@bp.get("/me")
@jwt_required()
def my_performance():
    """Return only the authenticated employee's own performance information."""
    principal = auth_service.current_principal()
    require(principal, Permission.PERFORMANCE_VIEW_SELF)
    if not principal.employee_id:
        raise ValidationError(message="Your account is not linked to an employee record.")
    return jsonify(performance_service.my_performance(principal))


@bp.post("/reviews")
@jwt_required()
def create_review():
    principal = auth_service.current_principal()
    require(principal, Permission.PERFORMANCE_MANAGE)
    payload = load_or_raise(ReviewSchema(), body())
    employee = employee_service.resolve_employee(principal, payload.pop("employee_id"))
    return jsonify(performance_service.create_review(principal, employee, payload)), 201


@bp.get("/reviews/<int:review_id>")
@jwt_required()
def get_review(review_id):
    principal = auth_service.current_principal()
    return jsonify(performance_service.get_review(principal, review_id).to_dict())


@bp.patch("/reviews/<int:review_id>")
@jwt_required()
def submit_review(review_id):
    principal = auth_service.current_principal()
    payload = load_or_raise(ReviewUpdateSchema(), body(), partial=True)
    return jsonify(performance_service.submit_review(principal, review_id, payload))
