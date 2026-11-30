"""Network, database and email settings a public deployment must get right.

Messages name the setting but never echo its value, so startup errors and
logs cannot leak secrets such as a password inside DATABASE_URL.
"""

from urllib.parse import urlsplit

from sqlalchemy.engine import make_url

LOCAL_HOSTS = frozenset({"localhost", "127.0.0.1", "::1", "0.0.0.0"})
SAFE_SSL_MODES = frozenset({"require", "verify-ca", "verify-full"})


def _is_local(host: str | None) -> bool:
    return not host or host.lower() in LOCAL_HOSTS


def cors_problems(origins) -> list[str]:
    # Same-origin deployments (example.com + example.com/api) need no origins at all.
    for origin in origins or []:
        parts = urlsplit(origin)
        if origin.strip() == "*" or parts.scheme != "https" or _is_local(parts.hostname):
            return ["CORS_ORIGINS must list only exact https:// origins (no *, no localhost)."]
    return []


def frontend_url_problems(url: str | None) -> list[str]:
    parts = urlsplit(url or "")
    if parts.scheme != "https" or _is_local(parts.hostname):
        return ["FRONTEND_URL must be the public https:// address used in emails."]
    return []


def database_ssl_problems(database_url: str) -> list[str]:
    # A database on another machine must be reached over TLS; local sockets need not.
    try:
        url = make_url(database_url)
    except Exception:  # noqa: BLE001 - an unparseable URL is reported elsewhere
        return []
    if _is_local(url.host) or url.query.get("sslmode") in SAFE_SSL_MODES:
        return []
    return ["DATABASE_URL must use ?sslmode=require (or verify-full) for a remote database."]


def mail_problems(config) -> list[str]:
    sender = config.get("MAIL_DEFAULT_SENDER") or ""
    if not config.get("MAIL_SERVER") or "localhost" in sender or "@" not in sender:
        return ["Set MAIL_SERVER and a real MAIL_DEFAULT_SENDER; invitations and "
                "verification emails need them."]
    return []


def cookie_problems(config) -> list[str]:
    if not config.get("REFRESH_COOKIE_SECURE", True):
        return ["REFRESH_COOKIE_SECURE must be enabled: the session cookie needs HTTPS."]
    return []


def storage_problems(config) -> list[str]:
    path = config.get("DOCUMENT_STORAGE_PATH") or ""
    if not path.startswith("/"):
        return ["Set DOCUMENT_STORAGE_PATH to an absolute, private, backed-up directory; "
                "employee documents are stored there."]
    return []


def deployment_problems(config) -> list[str]:
    return (cors_problems(config.get("CORS_ORIGINS"))
            + frontend_url_problems(config.get("FRONTEND_URL"))
            + database_ssl_problems(config.get("SQLALCHEMY_DATABASE_URI") or "")
            + mail_problems(config) + cookie_problems(config) + storage_problems(config))


def deployment_warnings(config) -> list[str]:
    if not int(config.get("PROXY_FIX_COUNT") or 0):
        return ["PROXY_FIX_COUNT is 0: behind a reverse proxy every client will appear "
                "with the proxy's IP in audit logs. Set it to the number of trusted proxies."]
    return []
