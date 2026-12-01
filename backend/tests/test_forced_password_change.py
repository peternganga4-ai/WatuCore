"""Forced password change after an admin reset, and session invalidation."""

from app.extensions import db
from tests.helpers import TEST_PASSWORD, add_user, bearer, tenant, token_for

TEMPORARY = "Temporary#2026"
CHOSEN = "MyOwnChoice#2026"


def _reset_staff_password(test_client, admin_access):
    with test_client.application.app_context():
        staff = add_user(tenant(), "staff@example.test", "employee")
        db.session.commit()
        staff_id, old_token = staff.id, token_for(staff)
    response = test_client.post(f"/api/v1/admin/users/{staff_id}/reset-password",
                                headers=bearer(admin_access), json={"password": TEMPORARY})
    assert response.status_code == 200
    return old_token


def _login(test_client, password, email="staff@example.test"):
    response = test_client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200
    return response.get_json()["accessToken"]


def test_admin_reset_ends_the_users_existing_sessions(client):
    test_client, admin_access, _ = client
    old_token = _reset_staff_password(test_client, admin_access)
    # Issued before the reset, so its password stamp no longer matches.
    assert test_client.get("/api/v1/auth/me", headers=bearer(old_token)).status_code == 401


def test_flagged_user_can_only_see_themselves_change_password_or_sign_out(client):
    test_client, admin_access, _ = client
    _reset_staff_password(test_client, admin_access)
    token = _login(test_client, TEMPORARY)
    me = test_client.get("/api/v1/auth/me", headers=bearer(token))
    assert me.status_code == 200 and me.get_json()["mustChangePassword"] is True
    # Direct API calls are refused on the server, not just hidden by the frontend.
    for method, url in [("get", "/api/v1/notifications"), ("get", "/api/v1/payroll/me"),
                        ("patch", "/api/v1/auth/me"), ("get", "/api/v1/employees")]:
        response = getattr(test_client, method)(url, headers=bearer(token), json={})
        assert response.status_code == 403, url


def test_changing_the_password_clears_the_flag_and_requires_a_new_sign_in(client):
    test_client, admin_access, _ = client
    _reset_staff_password(test_client, admin_access)
    token = _login(test_client, TEMPORARY)
    change = test_client.post("/api/v1/auth/change-password", headers=bearer(token),
                              json={"currentPassword": TEMPORARY, "newPassword": CHOSEN})
    assert change.status_code == 200
    # Even the session that made the change ends; the user signs in again.
    assert test_client.get("/api/v1/auth/me", headers=bearer(token)).status_code == 401
    fresh = _login(test_client, CHOSEN)
    me = test_client.get("/api/v1/auth/me", headers=bearer(fresh)).get_json()
    assert me["mustChangePassword"] is False
    assert test_client.get("/api/v1/notifications", headers=bearer(fresh)).status_code == 200


def test_the_new_password_must_follow_the_policy(client):
    test_client, admin_access, _ = client
    _reset_staff_password(test_client, admin_access)
    token = _login(test_client, TEMPORARY)
    weak = test_client.post("/api/v1/auth/change-password", headers=bearer(token),
                            json={"currentPassword": TEMPORARY, "newPassword": "weakpassword"})
    assert weak.status_code == 422


def test_a_voluntary_password_change_also_ends_the_current_session(client):
    test_client, admin_access, _ = client
    change = test_client.post("/api/v1/auth/change-password", headers=bearer(admin_access),
                              json={"currentPassword": TEST_PASSWORD, "newPassword": CHOSEN})
    assert change.status_code == 200
    assert test_client.get("/api/v1/auth/me", headers=bearer(admin_access)).status_code == 401
    assert _login(test_client, CHOSEN, email="admin-a@example.test")


def test_users_without_the_flag_are_unaffected(client):
    test_client, admin_access, _ = client
    assert test_client.get("/api/v1/employees", headers=bearer(admin_access)).status_code == 200
