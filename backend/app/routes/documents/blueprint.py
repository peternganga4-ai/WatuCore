"""The documents blueprint. Ownership and tenant rules live in document_service."""

from flask import Blueprint

from app.core.permissions import Permission
from app.routes.common import require
from app.services import auth_service

bp = Blueprint("documents", __name__, url_prefix="")


def _principal():
    principal = auth_service.current_principal()
    require(principal, Permission.ORG_VIEW)
    return principal
