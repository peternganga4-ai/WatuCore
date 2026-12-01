"""JWT handling guarantees, pinned against the installed PyJWT version.

Run before any PyJWT or Flask-JWT-Extended upgrade: a library change in how
signatures, algorithms or expiry are checked would let forged tokens in.
"""

import base64
import json
from datetime import timedelta

from flask_jwt_extended import create_access_token

from tests.helpers import TEST_PASSWORD, bearer


def _segment(token: str, index: int) -> dict:
    part = token.split(".")[index]
    return json.loads(base64.urlsafe_b64decode(part + "=" * (-len(part) % 4)))


def _login(test_client) -> str:
    response = test_client.post("/api/v1/auth/login", json={
        "email": "admin-a@example.test", "password": TEST_PASSWORD})
    assert response.status_code == 200
    return response.get_json()["accessToken"]


def test_login_token_uses_hs256_and_a_string_subject(client):
    # PyJWT 2.10+ rejects non-string "sub" claims, which would log everyone out.
    token = _login(client[0])
    assert _segment(token, 0)["alg"] == "HS256"
    assert isinstance(_segment(token, 1)["sub"], str)
    assert client[0].get("/api/v1/auth/me", headers=bearer(token)).status_code == 200


def test_tampered_signature_is_rejected(client):
    head, payload, signature = _login(client[0]).split(".")
    forged = f"{head}.{payload}.{signature[:-4]}AAAA"
    assert client[0].get("/api/v1/auth/me", headers=bearer(forged)).status_code == 401


def test_unsigned_alg_none_token_is_rejected(client):
    payload = _login(client[0]).split(".")[1]
    unsigned = base64.urlsafe_b64encode(b'{"alg":"none","typ":"JWT"}').rstrip(b"=").decode()
    response = client[0].get("/api/v1/auth/me", headers=bearer(f"{unsigned}.{payload}."))
    assert response.status_code == 401


def test_expired_token_is_rejected(client):
    test_client = client[0]
    with test_client.application.app_context():
        expired = create_access_token(identity="1", expires_delta=timedelta(seconds=-5))
    assert test_client.get("/api/v1/auth/me", headers=bearer(expired)).status_code == 401


def test_rotating_the_jwt_secret_invalidates_old_sessions(client):
    # Rotating JWT_SECRET_KEY is the emergency "log everyone out" switch: every
    # token signed with the previous key must stop working at once.
    test_client = client[0]
    old_token = _login(test_client)
    test_client.application.config["JWT_SECRET_KEY"] = "rotated-test-signing-key-" + "x" * 40
    assert test_client.get("/api/v1/auth/me", headers=bearer(old_token)).status_code == 401
    new_token = _login(test_client)
    assert test_client.get("/api/v1/auth/me", headers=bearer(new_token)).status_code == 200
