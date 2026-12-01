"""Refresh token in an httpOnly cookie: attributes, CSRF header, rotation, logout."""

from datetime import timedelta

from app.config import BaseConfig
from app.services.refresh_cookie import COOKIE_NAME, COOKIE_PATH
from tests.helpers import TEST_PASSWORD, bearer

CSRF = {"X-Requested-With": "XMLHttpRequest"}
LOGIN = {"email": "admin-a@example.test", "password": TEST_PASSWORD}


def _cookie(test_client):
    cookie = test_client.get_cookie(COOKIE_NAME, path=COOKIE_PATH)
    return cookie.value if cookie else None


def test_login_sets_a_hardened_cookie_and_never_returns_the_token_in_json(client):
    response = client[0].post("/api/v1/auth/login", json=LOGIN)
    assert response.status_code == 200
    assert "refreshToken" not in response.get_json() and response.get_json()["accessToken"]
    header = next(h for h in response.headers.getlist("Set-Cookie") if h.startswith(COOKIE_NAME))
    for attribute in ("HttpOnly", "Secure", "SameSite=Strict", f"Path={COOKIE_PATH}",
                      f"Max-Age={14 * 24 * 3600}"):
        assert attribute in header, attribute


def test_refresh_uses_only_the_cookie_and_rotates_it(client):
    test_client = client[0]
    test_client.post("/api/v1/auth/login", json=LOGIN)
    first = _cookie(test_client)
    refreshed = test_client.post("/api/v1/auth/refresh", headers=CSRF)
    assert refreshed.status_code == 200 and "refreshToken" not in refreshed.get_json()
    assert _cookie(test_client) not in (None, first)
    me = test_client.get("/api/v1/auth/me", headers=bearer(refreshed.get_json()["accessToken"]))
    assert me.status_code == 200


def test_refresh_and_logout_require_the_csrf_header(client):
    test_client = client[0]
    test_client.post("/api/v1/auth/login", json=LOGIN)
    assert test_client.post("/api/v1/auth/refresh").status_code == 403
    assert test_client.post("/api/v1/auth/logout").status_code == 403


def test_a_refresh_token_in_the_body_is_ignored(client):
    test_client = client[0]
    test_client.post("/api/v1/auth/login", json=LOGIN)
    token = _cookie(test_client)
    test_client.delete_cookie(COOKIE_NAME, path=COOKIE_PATH)
    # Only the httpOnly cookie counts; a token copied into the body must not work.
    response = test_client.post("/api/v1/auth/refresh", headers=CSRF, json={"refreshToken": token})
    assert response.status_code == 401


def test_logout_revokes_and_clears_the_cookie(client):
    test_client = client[0]
    test_client.post("/api/v1/auth/login", json=LOGIN)
    token = _cookie(test_client)
    assert test_client.post("/api/v1/auth/logout", headers=CSRF).status_code == 200
    assert _cookie(test_client) is None
    # Replaying the old cookie by hand fails: logout revoked it on the server.
    test_client.set_cookie(COOKIE_NAME, token, path=COOKIE_PATH)
    assert test_client.post("/api/v1/auth/refresh", headers=CSRF).status_code == 401


def test_each_device_keeps_its_own_session(app, client):
    laptop, phone = client[0], app.test_client()
    laptop.post("/api/v1/auth/login", json=LOGIN)
    phone.post("/api/v1/auth/login", json=LOGIN)
    # Logout revokes only this device's refresh token.
    laptop.post("/api/v1/auth/logout", headers=CSRF)
    assert phone.post("/api/v1/auth/refresh", headers=CSRF).status_code == 200


def test_access_tokens_default_to_fifteen_minutes():
    # Applies unless JWT_ACCESS_TOKEN_MINUTES overrides it in the environment.
    import os
    if "JWT_ACCESS_TOKEN_MINUTES" not in os.environ:
        assert BaseConfig.JWT_ACCESS_TOKEN_EXPIRES == timedelta(minutes=15)
    assert BaseConfig.JWT_REFRESH_TOKEN_EXPIRES == timedelta(days=14)
