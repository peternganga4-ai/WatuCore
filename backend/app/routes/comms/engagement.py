"""Announcement engagement: reactions, receipts, public comments and private replies.

Public comments and private replies have separate endpoints; the public list
never contains private replies (enforced in engagement_service.comments).
"""

from flask import jsonify
from flask_jwt_extended import jwt_required

from app.core.permissions import Permission
from app.routes.common import body, require
from app.schemas.base import load_or_raise
from app.schemas.self_service import CommentSchema, ModerationSchema, ReactionSchema
from app.services import auth_service, engagement_service as engagement
from .blueprint import bp


def _viewer():
    principal = auth_service.current_principal()
    require(principal, Permission.ANNOUNCEMENT_VIEW)
    return principal


@bp.get("/announcements/<int:announcement_id>/comments")
@jwt_required()
def announcement_public_comments(announcement_id):
    return jsonify(engagement.public_comments(_viewer(), announcement_id))


@bp.get("/announcements/<int:announcement_id>/private-replies")
@jwt_required()
def announcement_private_replies(announcement_id):
    return jsonify(engagement.private_threads(_viewer(), announcement_id))


@bp.post("/announcements/<int:announcement_id>/comments")
@jwt_required()
def announcement_add_comment(announcement_id):
    payload = load_or_raise(CommentSchema(), body())
    return jsonify(engagement.add_comment(_viewer(), announcement_id, payload)), 201


@bp.get("/announcements/<int:announcement_id>/reaction")
@jwt_required()
def announcement_get_reactions(announcement_id):
    return jsonify(engagement.get_reactions(_viewer(), announcement_id))


@bp.get("/announcements/<int:announcement_id>/reactions")
@jwt_required()
def announcement_reactors(announcement_id):
    """Who reacted, newest first: display name, reaction and time only."""
    return jsonify(engagement.reaction_details(_viewer(), announcement_id))


@bp.put("/announcements/<int:announcement_id>/reaction")
@jwt_required()
def announcement_set_reaction(announcement_id):
    payload = load_or_raise(ReactionSchema(), body())
    return jsonify(engagement.set_reaction(_viewer(), announcement_id, payload["reaction"]))


@bp.post("/announcements/<int:announcement_id>/read")
@jwt_required()
def announcement_mark_read(announcement_id):
    return jsonify(engagement.mark_read(_viewer(), announcement_id))


@bp.post("/announcements/<int:announcement_id>/acknowledge")
@jwt_required()
def announcement_acknowledge(announcement_id):
    return jsonify(engagement.acknowledge(_viewer(), announcement_id))


@bp.get("/announcements/<int:announcement_id>/acknowledgements")
@jwt_required()
def announcement_acknowledgements(announcement_id):
    return jsonify(engagement.acknowledgement_report(_viewer(), announcement_id))


@bp.get("/announcements/<int:announcement_id>/engagement")
@jwt_required()
def announcement_statistics(announcement_id):
    return jsonify(engagement.engagement_statistics(_viewer(), announcement_id))


@bp.patch("/announcement-comments/<int:comment_id>/moderation")
@jwt_required()
def announcement_moderate(comment_id):
    payload = load_or_raise(ModerationSchema(), body())
    return jsonify(engagement.moderate_comment(_viewer(), comment_id, payload["hidden"]))
