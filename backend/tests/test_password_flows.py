"""Password policy through the real endpoints: register, login, change, invite, admin reset."""

from app.extensions import db
from app.models import User
from app.services.auth_service import create_account_token
from tests.helpers import TEST_PASSWORD, add_user, bearer, tenant

GOOD = "Watucore#2026"
OVERSIZED_MULTIBYTE = "A!" + "é" * 36  # 74 bytes, 38 characters


def _register(test_client, password):
    return test_client.post("/api/v1/auth/register", json={
        "companyName": "Policy Co", "fullName": "Policy Owner",
        "email": "owner@policy.example.test", "password": password})


def test_registration_enforces_the_policy_with_field_errors(client):
    test_client = client[0]
    weak = _register(test_client, "password")
    assert weak.status_code == 422
    assert len(weak.get_json()["errors"]["password"]) == 2  # no uppercase, no special
    assert _register(test_client, OVERSIZED_MULTIBYTE).status_code == 422
    assert _register(test_client, GOOD).status_code == 201


def test_login_failures_are_identical_for_oversized_wrong_and_unknown(client):
    test_client = client[0]
    attempts = [("admin-a@example.test", "A!" + "a" * 100),
                ("admin-a@example.test", "Wrong#Password1"),
                ("nobody@example.test", "A!" + "a" * 100)]
    responses = [test_client.post("/api/v1/auth/login", json={"email": email, "password": pw})
                 for email, pw in attempts]
    assert {response.status_code for response in responses} == {401}
    assert len({str(response.get_json()) for response in responses}) == 1


def test_existing_password_that_predates_the_policy_still_logs_in(client):
    test_client = client[0]
    with test_client.application.app_context():
        legacy = add_user(tenant(), "legacy@example.test", "employee")
        legacy.set_password("oldpassword1")  # no uppercase, no special character
        db.session.commit()
    response = test_client.post("/api/v1/auth/login", json={
        "email": "legacy@example.test", "password": "oldpassword1"})
    assert response.status_code == 200


def test_change_password_enforces_the_policy(client):
    test_client, access, _ = client
    def change(new):
        return test_client.post("/api/v1/auth/change-password", headers=bearer(access),
                                json={"currentPassword": TEST_PASSWORD, "newPassword": new})
    assert change("weakpassword").status_code == 422
    assert change(OVERSIZED_MULTIBYTE).status_code == 422
    assert change(GOOD).status_code == 200
    login = test_client.post("/api/v1/auth/login", json={
        "email": "admin-a@example.test", "password": GOOD})
    assert login.status_code == 200


def test_invitation_activation_enforces_the_policy(client):
    test_client = client[0]
    with test_client.application.app_context():
        invited = User(name="Invited", email="invited@example.test", role="employee",
                       organisation_id=tenant().id, status="Pending Verification",
                       is_active=False, email_verified=False)
        invited.set_password("Placeholder#1")
        db.session.add(invited)
        db.session.flush()
        token = create_account_token(invited, purpose="invite")
        db.session.commit()
    url = "/api/v1/auth/activate-invitation"
    weak = test_client.post(url, json={"token": token, "password": "nouppercase!"})
    assert weak.status_code == 422
    assert test_client.post(url, json={"token": token, "password": GOOD}).status_code == 200


def test_admin_reset_enforces_the_policy(client):
    test_client, access, _ = client
    with test_client.application.app_context():
        staff = add_user(tenant(), "staff@example.test", "employee")
        db.session.commit()
        url = f"/api/v1/admin/users/{staff.id}/reset-password"
    weak = test_client.post(url, headers=bearer(access), json={"password": "short"})
    assert weak.status_code == 422
    response = test_client.post(url, headers=bearer(access), json={"password": GOOD})
    assert response.status_code == 200
    assert response.get_json()["temporaryPassword"] is None
