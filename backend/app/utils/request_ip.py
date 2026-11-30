"""The caller's IP address, for audit logs and session records."""

from flask import request


def client_ip() -> str | None:
    """Return the connecting client's address.

    X-Forwarded-For is deliberately NOT read here: any client can send that
    header, so trusting it lets attackers forge the IPs in audit logs. Behind a
    reverse proxy, set PROXY_FIX_COUNT so Werkzeug's ProxyFix (configured in
    the app factory) rewrites remote_addr from the proxy's own header.
    """
    try:
        return request.remote_addr
    except RuntimeError:  # outside a request, e.g. a CLI command
        return None
