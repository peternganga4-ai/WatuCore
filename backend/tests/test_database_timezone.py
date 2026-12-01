"""Every PostgreSQL connection runs in UTC, so stored timestamps are never shifted."""

import pytest
from sqlalchemy import text

from app.config.database import UTC_SESSION_OPTION, with_utc_sessions
from app.extensions import db

PG_URI = "postgresql+psycopg2://user@localhost/example_test"


def test_postgres_connections_are_pinned_to_utc():
    options = with_utc_sessions({"SQLALCHEMY_DATABASE_URI": PG_URI,
                                 "SQLALCHEMY_ENGINE_OPTIONS": {"pool_pre_ping": True}})
    assert options == {"pool_pre_ping": True,
                       "connect_args": {"options": UTC_SESSION_OPTION}}


def test_existing_libpq_options_are_kept_and_utc_is_applied_last():
    timeout = "-c statement_timeout=5000"
    config = {"SQLALCHEMY_DATABASE_URI": PG_URI,
              "SQLALCHEMY_ENGINE_OPTIONS": {"connect_args": {"options": timeout}}}
    options = with_utc_sessions(config)
    assert options["connect_args"]["options"] == f"{timeout} {UTC_SESSION_OPTION}"
    # The class-level settings are shared by every app, so they must never be mutated.
    assert config["SQLALCHEMY_ENGINE_OPTIONS"]["connect_args"]["options"] == timeout


def test_sqlite_is_left_unchanged():
    options = with_utc_sessions({"SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
                                 "SQLALCHEMY_ENGINE_OPTIONS": {}})
    assert options == {}


def test_live_postgres_session_reports_utc(app):
    with app.app_context():
        if db.engine.dialect.name != "postgresql":
            pytest.skip("only meaningful against PostgreSQL")
        assert db.session.execute(text("SHOW timezone")).scalar() == "UTC"
