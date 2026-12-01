"""Company sign-up, email verification and invitation activation."""

from flask import jsonify

from app.routes.common import body
from app.schemas.auth import InvitationActivationSchema, RegisterCompanySchema
from app.schemas.base import load_or_raise
from app.services import auth_service
from .blueprint import bp


@bp.post("/register")
def register_company():
    payload = load_or_raise(RegisterCompanySchema(), body())
    return jsonify(auth_service.register_company(payload)), 201


@bp.post("/verify-email")
def verify_email():
    return jsonify(auth_service.verify_email(body().get("token")))


@bp.post("/activate-invitation")
def activate_invitation():
    payload = load_or_raise(InvitationActivationSchema(), body())
    return jsonify(auth_service.activate_invitation(payload["token"], payload["password"]))
