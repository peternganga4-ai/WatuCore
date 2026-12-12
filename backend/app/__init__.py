"""Watucore HRMS application factory."""


from flask import Flask, jsonify
from werkzeug.middleware.proxy_fix import ProxyFix

from app.config import DEV_DATABASE_URL, resolve_config
from app.config.database import with_utc_sessions
from app.core.error_handlers import register_error_handlers
from app.core.production_checks import check_production_settings
from app.core.storage_checks import check_storage_settings
from app.core.security_headers import register_security_headers
from app.commands.document_storage_check import register_document_commands
from app.commands.session_cleanup import register_session_commands
from app.extensions import bcrypt, cors, db, jwt, migrate


def create_app(config_name=None, config_object=None):
    app = Flask(__name__)
    config = config_object or resolve_config(config_name)
    app.config.from_object(config)
    # Any non-debug, non-test server must have real secrets and a real
    # database. Never silently fall back to the development defaults.
    if not app.testing and app.config.get("DEBUG") is False:
        check_production_settings(app.config, DEV_DATABASE_URL, app.logger)
    else:
        check_storage_settings(app.config)  # no silent fallback from R2 to local

    proxy_count = int(app.config.get("PROXY_FIX_COUNT", 0) or 0)
    if proxy_count > 0:
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=proxy_count, x_proto=proxy_count,
                                x_host=proxy_count, x_port=proxy_count)

    # Set from the final URI, so a config_object or TEST_DATABASE_URL is covered too.
    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = with_utc_sessions(app.config)
    db.init_app(app)
    migrate.init_app(app, db)
    bcrypt.init_app(app)
    jwt.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}},
                  supports_credentials=False)
    register_security_headers(app)

    # Ensure all model metadata is imported before migrations inspect it.
    from importlib import import_module
    import_module("app.models")  # noqa: F401
    from app.routes import register_routes
    register_routes(app)

    register_error_handlers(app, jwt)

    @app.get("/health")
    def health():
        from sqlalchemy import text
        db.session.execute(text("SELECT 1"))
        return jsonify({"status": "ok", "database": "ok"})

    register_session_commands(app)
    register_document_commands(app)

    @app.cli.command("seed-dev")
    def seed_dev():
        """Idempotently seed a local development tenant and platform account."""
        from app.services.seed_service import seed_development

        seed_development(app)

    return app
