"""Authentication flows: health, bearer enforcement, signup, verification, sessions."""

from app.services.refresh_cookie import COOKIE_NAME, COOKIE_PATH
from tests.helpers import TEST_PASSWORD

CSRF = {"X-Requested-With": "XMLHttpRequest"}


def _refresh_cookie(test_client):
    cookie = test_client.get_cookie(COOKIE_NAME, path=COOKIE_PATH)
    return cookie.value if cookie else None


def test_health_checks_database(client):
    test_client, _, _ = client
    response = test_client.get("/health")
    assert response.status_code == 200
    assert response.json == {"status": "ok", "database": "ok"}


def test_auth_endpoints_do_not_accept_missing_bearer_token(client):
    test_client, _, _ = client
    response = test_client.get("/api/v1/auth/me")
    assert response.status_code == 401


def test_public_signup_rejects_invalid_payload(client):
    test_client, _, _ = client
    response = test_client.post("/api/v1/auth/register", json={"email": "bad"})
    assert response.status_code == 422


def test_registration_verification_is_single_use_and_login_requires_verified_email(client):
    test_client, _, _ = client
    credentials = {"email": "amina@northstar.example", "password": TEST_PASSWORD}
    response = test_client.post("/api/v1/auth/register", json={
        "companyName": "Northstar Works", "fullName": "Amina Admin", **credentials,
    })
    assert response.status_code == 201
    # The token is only echoed back in testing/debug; production sends it by email.
    token = response.json["verificationToken"]
    assert test_client.post("/api/v1/auth/login", json=credentials).status_code == 401

    verified = test_client.post("/api/v1/auth/verify-email", json={"token": token})
    assert verified.status_code == 200
    # Verification links are single use: replaying one must fail.
    assert test_client.post("/api/v1/auth/verify-email", json={"token": token}).status_code == 401
    login_after_verify = test_client.post("/api/v1/auth/login", json=credentials)
    assert login_after_verify.status_code == 200
    assert login_after_verify.json["user"]["role"] == "company_admin"


def test_refresh_rotation_and_logout_use_the_httponly_cookie(client):
    test_client, _, _ = client
    login = test_client.post("/api/v1/auth/login", json={
        "email": "admin-a@example.test", "password": TEST_PASSWORD,
    })
    assert login.status_code == 200 and "refreshToken" not in login.json
    original = _refresh_cookie(test_client)

    rotated = test_client.post("/api/v1/auth/refresh", headers=CSRF)
    assert rotated.status_code == 200
    assert _refresh_cookie(test_client) != original

    # Re-presenting a rotated refresh token is rejected.
    test_client.set_cookie(COOKIE_NAME, original, path=COOKIE_PATH)
    assert test_client.post("/api/v1/auth/refresh", headers=CSRF).status_code == 401

    access = rotated.json["accessToken"]
    logout = test_client.post("/api/v1/auth/logout",
                              headers={**CSRF, "Authorization": f"Bearer {access}"})
    assert logout.status_code == 200
    # Logout blocklists the access token immediately, not at expiry.
    protected = test_client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {access}"})
    assert protected.status_code == 401
