"""Production configuration fails closed instead of falling back to dev.

Configs are built in the test, so the real .env and database are never used,
and create_app never opens a database connection.
"""

import pytest

from app import create_app
from app.config import DEV_DATABASE_URL, DevelopmentConfig, ProductionConfig, resolve_config
from tests.production_config import _production

def test_production_starts_with_safe_settings():
    app = create_app(config_object=_production())
    assert app.debug is False and app.testing is False


@pytest.mark.parametrize("overrides", [
    {"SECRET_KEY": "dev-only-secret-key" + "x" * 20},
    {"JWT_SECRET_KEY": "change-me-" + "x" * 30},
    {"SECRET_KEY": "too-short"},
    {"JWT_SECRET_KEY": "s" * 40},  # same value as SECRET_KEY
    {"SQLALCHEMY_DATABASE_URI": DEV_DATABASE_URL},
    {"SQLALCHEMY_DATABASE_URI": "sqlite:///production.db"},
])
def test_production_refuses_unsafe_settings(overrides):
    with pytest.raises(RuntimeError, match="unsafe settings"):
        create_app(config_object=_production(**overrides))


@pytest.mark.parametrize("name", ["prodution", "prod", "staging", "dev"])
def test_unknown_environment_names_stop_startup(name):
    with pytest.raises(RuntimeError, match="Unknown environment"):
        resolve_config(name)


def test_known_environment_names_still_resolve(monkeypatch):
    monkeypatch.delenv("FLASK_ENV", raising=False)
    assert resolve_config() is DevelopmentConfig  # local development stays the default
    assert resolve_config(" Production ") is ProductionConfig
    assert resolve_config("testing").TESTING is True
