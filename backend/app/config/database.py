"""Database connection settings that every environment needs."""

from sqlalchemy.engine import make_url

# The code writes naive UTC datetimes (naive_utcnow) into timestamptz columns. PostgreSQL
# reads a naive value in the *session* time zone, so on a server set to Africa/Nairobi every
# stored time came out three hours early and password-change and token checks failed.
# Pinning each connection to UTC makes the stored instant match what the code meant, no
# matter how the server, the role or the database is configured.
UTC_SESSION_OPTION = "-c timezone=UTC"


def with_utc_sessions(config):
    """Return engine options that open every PostgreSQL connection in UTC.

    Other databases (SQLite in tests) are returned unchanged. Any libpq ``options`` the
    deployment already sets are kept, and the UTC setting is appended so it wins.
    """
    options = dict(config.get("SQLALCHEMY_ENGINE_OPTIONS") or {})
    if make_url(config["SQLALCHEMY_DATABASE_URI"]).get_backend_name() != "postgresql":
        return options
    connect_args = dict(options.get("connect_args") or {})
    existing = connect_args.get("options", "")
    connect_args["options"] = f"{existing} {UTC_SESSION_OPTION}".strip()
    options["connect_args"] = connect_args
    return options
