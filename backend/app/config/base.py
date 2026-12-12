"""Settings shared by every environment."""

import os
from datetime import timedelta

from app.config.env import DEV_DATABASE_URL, _bool, _int


class BaseConfig:
    """Everything shared by the dev, test and production configurations."""

    SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-secret-key")
    JSON_SORT_KEYS = False
    JSONIFY_PRETTYPRINT_REGULAR = False

    # --- Database ---------------------------------------------------------
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        DEV_DATABASE_URL,
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
        "pool_recycle": 280,
    }

    # --- JWT --------------------------------------------------------------
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", SECRET_KEY)
    # Short-lived access token; sessions renew silently via the httpOnly refresh cookie.
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(minutes=_int("JWT_ACCESS_TOKEN_MINUTES", 15))
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=_int("JWT_REFRESH_TOKEN_DAYS", 14))
    JWT_TOKEN_LOCATION = ["headers"]
    JWT_HEADER_NAME = "Authorization"
    JWT_HEADER_TYPE = "Bearer"
    JWT_ERROR_MESSAGE_KEY = "message"
    JWT_BLOCKLIST_ENABLED = True
    # Secure (HTTPS-only) refresh cookie; production refuses to start without it.
    REFRESH_COOKIE_SECURE = _bool("REFRESH_COOKIE_SECURE", True)
    EMAIL_VERIFICATION_HOURS = _int("EMAIL_VERIFICATION_HOURS", 24)
    MAIL_SERVER = os.getenv("MAIL_SERVER")
    MAIL_PORT = _int("MAIL_PORT", 587)
    MAIL_USERNAME = os.getenv("MAIL_USERNAME")
    MAIL_PASSWORD = os.getenv("MAIL_PASSWORD")
    MAIL_USE_TLS = _bool("MAIL_USE_TLS", True)
    MAIL_DEFAULT_SENDER = os.getenv("MAIL_DEFAULT_SENDER", "Watucore <noreply@localhost>")
    FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")
    # Minimum gap between invitation resends for one account (mail-bombing guard).
    INVITATION_RESEND_SECONDS = _int("INVITATION_RESEND_SECONDS", 60)

    # --- Employee documents -------------------------------------
    # "local" (default) or "r2" (private Cloudflare R2 bucket); see config/storage_settings.py.
    DOCUMENT_STORAGE_BACKEND = os.getenv("DOCUMENT_STORAGE_BACKEND", "local")
    # Local: a private directory outside any web root; production must set an absolute
    # path on persistent, backed-up storage (core/storage_checks.py).
    DOCUMENT_STORAGE_PATH = os.getenv("DOCUMENT_STORAGE_PATH")
    # R2: all four are required when selected. Never logged or shown to users.
    R2_ENDPOINT_URL = os.getenv("R2_ENDPOINT_URL")
    R2_BUCKET = os.getenv("R2_BUCKET")
    R2_ACCESS_KEY_ID = os.getenv("R2_ACCESS_KEY_ID")
    R2_SECRET_ACCESS_KEY = os.getenv("R2_SECRET_ACCESS_KEY")
    # Uploads are also bounded by MAX_CONTENT_LENGTH (4 MB) for the whole request.
    DOCUMENT_MAX_BYTES = _int("DOCUMENT_MAX_BYTES", 4 * 1024 * 1024 - 64 * 1024)

    # --- CORS -------------------------------------------------------------
    CORS_ORIGINS = [
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
        ).split(",")
        if origin.strip()
    ]

    # --- Behaviour --------------------------------------------------------
    BCRYPT_LOG_ROUNDS = 12
    LOGIN_RATE_LIMIT = _int("LOGIN_RATE_LIMIT", 10)
    LOGIN_RATE_WINDOW = _int("LOGIN_RATE_WINDOW", 900)

    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    MAX_CONTENT_LENGTH = 4 * 1024 * 1024  # 4 MB JSON bodies

    API_PREFIX = "/api/v1"
    PROXY_FIX_COUNT = _int("PROXY_FIX_COUNT", 0)
