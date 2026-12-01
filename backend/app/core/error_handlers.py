"""Turn authentication failures and errors into the API's JSON error shape.

Every error reply is {"message": str, "errors": dict | null} so the frontend
can show it directly. Unhandled errors return a generic message: details go
to the server log only, never to the client.
"""

from flask import jsonify
from sqlalchemy.exc import IntegrityError

from app.core.errors import ApiError
from app.extensions import db


def register_error_handlers(app, jwt) -> None:
    # Signed-out access tokens stay rejected until their natural expiry.
    @jwt.token_in_blocklist_loader
    def is_revoked(_header, payload):
        from app.models import AccessTokenBlocklist

        revoked = db.session.query(AccessTokenBlocklist.id).filter_by(jti=payload["jti"]).first()
        return revoked is not None

    @jwt.unauthorized_loader
    def missing_token(_reason):
        return jsonify({"message": "Authentication is required.", "errors": None}), 401

    @jwt.invalid_token_loader
    def invalid_token(_reason):
        return jsonify({"message": "The access token is invalid.", "errors": None}), 401

    @jwt.expired_token_loader
    def expired_token(_header, _payload):
        message = "Your session has expired. Please sign in again."
        return jsonify({"message": message, "errors": None}), 401

    @app.errorhandler(ApiError)
    def handle_api_error(error):
        return jsonify(error.to_dict()), int(error.status_code)

    # A constraint race (e.g. a double submit) becomes a clean 409, not a 500.
    @app.errorhandler(IntegrityError)
    def handle_integrity_error(_error):
        db.session.rollback()
        message = "The request conflicts with existing data."
        return jsonify({"message": message, "errors": None}), 409

    @app.errorhandler(404)
    def handle_not_found(_error):
        return jsonify({"message": "The requested resource was not found.", "errors": None}), 404

    @app.errorhandler(500)
    def handle_internal_error(error):
        db.session.rollback()
        app.logger.error("Unhandled application error: %s", error)
        return jsonify({"message": "An internal error occurred.", "errors": None}), 500
