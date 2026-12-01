"""The caller's own notifications and notification preferences."""

from flask import jsonify
from flask_jwt_extended import jwt_required

from app.core.permissions import Permission
from app.routes.common import body, int_param, require
from app.schemas.base import load_or_raise
from app.schemas.misc import NotificationPreferencesSchema
from app.services import auth_service, notification_service
from .blueprint import bp


@bp.get("/notifications")
@jwt_required()
def list_notifications():
    principal = auth_service.current_principal()
    require(principal, Permission.NOTIFICATION_VIEW_SELF)
    return jsonify(notification_service.list_notifications(
        principal.user,
        unread_only=bool(int_param("unreadOnly") or int_param("unread")),
        limit=int_param("limit", 50),
    ))


@bp.patch("/notifications/<int:notification_id>")
@jwt_required()
def mark_read(notification_id):
    principal = auth_service.current_principal()
    return jsonify(notification_service.mark_read(principal.user, notification_id))


@bp.delete("/notifications/<int:notification_id>")
@jwt_required()
def delete_notification(notification_id):
    """Dismissal deletes one of the caller's own notifications; the row is removed, not hidden."""
    principal = auth_service.current_principal()
    return jsonify(notification_service.dismiss(principal.user, notification_id))


@bp.post("/notifications/read-all")
@jwt_required()
def read_all():
    principal = auth_service.current_principal()
    return jsonify(notification_service.mark_all_read(principal.user))


@bp.post("/notifications/clear")
@jwt_required()
def clear():
    principal = auth_service.current_principal()
    return jsonify(notification_service.clear_read(principal.user))


@bp.get("/notifications/preferences")
@jwt_required()
def get_preferences():
    principal = auth_service.current_principal()
    return jsonify(notification_service.get_preferences(principal.user))


@bp.patch("/notifications/preferences")
@jwt_required()
def update_preferences():
    principal = auth_service.current_principal()
    payload = load_or_raise(NotificationPreferencesSchema(), body(), partial=True)
    return jsonify(notification_service.update_preferences(principal.user, payload))
