"""Per-environment overrides and the environment-name lookup."""

import os
from datetime import timedelta

from app.config.base import BaseConfig
from app.config.env import _bool


class DevelopmentConfig(BaseConfig):
    DEBUG = True
    REFRESH_COOKIE_SECURE = _bool("REFRESH_COOKIE_SECURE", False)  # plain-http LAN testing
    PROPAGATE_EXCEPTIONS = True
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}


class TestingConfig(BaseConfig):
    TESTING = True
    DEBUG = False
    PROPAGATE_EXCEPTIONS = True
    SQLALCHEMY_DATABASE_URI = os.getenv("TEST_DATABASE_URL", "sqlite:///:memory:")
    SQLALCHEMY_ENGINE_OPTIONS = {}
    BCRYPT_LOG_ROUNDS = 4  # keep the suite fast
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(minutes=30)
    RATELIMIT_ENABLED = False
    INVITATION_RESEND_SECONDS = 0  # tests that need the cool-down set it themselves
    WTF_CSRF_ENABLED = False
    # Tests never reach a real bucket, whatever backend/.env selects.
    DOCUMENT_STORAGE_BACKEND = "local"


class ProductionConfig(BaseConfig):
    DEBUG = False
    PROPAGATE_EXCEPTIONS = False


CONFIG_MAP = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}


def resolve_config(name: str | None = None):
    key = (name or os.getenv("FLASK_ENV") or "development").strip().lower()
    # Fail closed: a typo such as "prodution" must never quietly start in development mode.
    if key not in CONFIG_MAP:
        raise RuntimeError(f"Unknown environment '{key}'. Use one of: {', '.join(CONFIG_MAP)}.")
    return CONFIG_MAP[key]
