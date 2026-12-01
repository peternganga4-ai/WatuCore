"""Announcements: audience-filtered listing; create, edit, publish and delete for managers."""

from flask import jsonify
from flask_jwt_extended import jwt_required

from app.core.permissions import Permission
from app.routes.common import body, int_param, require
from app.schemas.base import load_or_raise
from app.schemas.misc import AnnouncementSchema, AnnouncementUpdateSchema
from app.services import auth_service, notification_service
from .blueprint import bp


@bp.get("/announcements")
@jwt_required()
def list_announcements():
    principal = auth_service.current_principal()
    require(principal, Permission.ANNOUNCEMENT_VIEW)
    # Audience, publication and expiry are filtered in the service.
    return jsonify(notification_service.list_announcements(principal, int_param("limit", 50)))


@bp.post("/announcements")
@jwt_required()
def create_announcement():
    principal = auth_service.current_principal()
    require(principal, Permission.ANNOUNCEMENT_MANAGE)
    return jsonify(notification_service.create_announcement(
        principal, load_or_raise(AnnouncementSchema(), body()))), 201


@bp.delete("/announcements/<int:announcement_id>")
@jwt_required()
def delete_announcement(announcement_id):
    principal = auth_service.current_principal()
    require(principal, Permission.ANNOUNCEMENT_MANAGE)
    return jsonify(notification_service.delete_announcement(principal, announcement_id))


@bp.patch("/announcements/<int:announcement_id>")
@jwt_required()
def update_announcement(announcement_id):
    """Edit content, audience or expiry; never notifies (publication is the notification point)."""
    principal = auth_service.current_principal()
    require(principal, Permission.ANNOUNCEMENT_MANAGE)
    payload = load_or_raise(AnnouncementUpdateSchema(), body(), partial=True)
    return jsonify(notification_service.update_announcement(principal, announcement_id, payload))


@bp.post("/announcements/<int:announcement_id>/publish")
@jwt_required()
def publish_announcement(announcement_id):
    """Publish a draft now and notify its audience once."""
    principal = auth_service.current_principal()
    require(principal, Permission.ANNOUNCEMENT_MANAGE)
    return jsonify(notification_service.publish_announcement(principal, announcement_id))
