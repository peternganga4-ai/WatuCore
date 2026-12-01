"""Production refuses unsafe network, database, email and cookie settings (D-03/04/07/08)."""

import logging

import pytest

from app import create_app
from tests.production_config import _production

SECRET_DB_PASSWORD = "Sup3rSecretDbPass"


@pytest.mark.parametrize("overrides", [
    {"CORS_ORIGINS": ["*"]},
    {"CORS_ORIGINS": ["http://localhost:5173"]},
    {"CORS_ORIGINS": ["https://127.0.0.1"]},
    {"CORS_ORIGINS": ["http://hr.example.com"]},  # not https
    {"FRONTEND_URL": "http://localhost:5173"},
    {"SQLALCHEMY_DATABASE_URI": "postgresql+psycopg2://app@db.example.com/prod"},
    {"SQLALCHEMY_DATABASE_URI": "postgresql+psycopg2://app@db.example.com/prod?sslmode=prefer"},
    {"MAIL_SERVER": None},
    {"MAIL_DEFAULT_SENDER": "Watucore <noreply@localhost>"},
    {"REFRESH_COOKIE_SECURE": False},
    {"DOCUMENT_STORAGE_PATH": None},
    {"DOCUMENT_STORAGE_PATH": "relative/documents"},
])
def test_unsafe_deployment_settings_stop_startup(overrides):
    with pytest.raises(RuntimeError, match="unsafe settings"):
        create_app(config_object=_production(**overrides))


@pytest.mark.parametrize("overrides", [
    {"CORS_ORIGINS": ["https://hr.example.com"]},
    # A local database may skip TLS; a remote one must verify it.
    {"SQLALCHEMY_DATABASE_URI": "postgresql+psycopg2://app@localhost/prod"},
    {"SQLALCHEMY_DATABASE_URI":
         "postgresql+psycopg2://app@db.example.com/prod?sslmode=verify-full"},
])
def test_safe_variants_are_accepted(overrides):
    assert create_app(config_object=_production(**overrides)).debug is False


def test_errors_never_echo_secret_values():
    url = f"postgresql+psycopg2://app:{SECRET_DB_PASSWORD}@db.example.com/prod"
    with pytest.raises(RuntimeError) as error:
        create_app(config_object=_production(SQLALCHEMY_DATABASE_URI=url, SECRET_KEY="short"))
    assert SECRET_DB_PASSWORD not in str(error.value) and "short" not in str(error.value)


def test_missing_proxy_configuration_is_a_warning_not_a_failure(caplog):
    with caplog.at_level(logging.WARNING):
        app = create_app(config_object=_production(PROXY_FIX_COUNT=0))
    assert app is not None
    assert any("PROXY_FIX_COUNT" in record.getMessage() for record in caplog.records)
