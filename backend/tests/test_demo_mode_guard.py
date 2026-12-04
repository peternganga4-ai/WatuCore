"""Demo Mode guard: blocks unapproved writes, leaves everything else to normal checks."""

import pytest

from app.config import BaseConfig
from app.extensions import db
from tests.helpers import TEST_PASSWORD, add_user, bearer, tenant

CSRF = {"X-Requested-With": "XMLHttpRequest"}
LOGIN = {"email": "admin-a@example.test", "password": TEST_PASSWORD}
BLOCKED = {"message": "This action is disabled in the public demo.", "code": "demo_read_only",
           "status": 403, "errors": None}


@pytest.fixture()
def demo(app):
    app.config["DEMO_MODE"] = True
    return app


def _blocked(response):
    return response.status_code == 403 and response.get_json() == BLOCKED


def test_demo_mode_is_off_by_default(app):
    assert BaseConfig.DEMO_MODE is False and app.config["DEMO_MODE"] is False


def test_writes_are_unchanged_when_off(client):
    test_client, token, _ = client
    created = test_client.post("/api/v1/departments", json={"name": "Operations"}, headers=bearer(token))
    assert created.status_code == 201 and created.get_json()["name"] == "Operations"


def test_blocked_writes_return_the_exact_403(demo, client):
    test_client, token, other = client
    for method, url in (("post", "/api/v1/departments"), ("patch", "/api/v1/settings/organisation"),
                        ("post", "/api/v1/admin/users"), ("patch", "/api/v1/auth/me"),
                        ("post", "/api/v1/auth/change-password"), ("delete", f"/api/v1/employees/{other}"),
                        ("post", "/api/v1/jobs"), ("patch", "/api/v1/platform/tenants/1/status")):
        response = getattr(test_client, method)(url, json={"name": "x"}, headers=bearer(token))
        assert _blocked(response), (method, url, response.status_code)


def test_anonymous_requests_cannot_bypass_the_guard(demo, client):
    test_client = client[0]
    assert _blocked(test_client.post("/api/v1/auth/register", json={"companyName": "X"}))
    assert _blocked(test_client.post("/api/v1/auth/activate-invitation", json={}))
    assert _blocked(test_client.post("/api/v1/departments", json={},
                                     headers={"X-HTTP-Method-Override": "GET"}))
    assert test_client.post("/api/v1/departments/", json={}).status_code == 404


def test_safe_methods_unknown_urls_and_wrong_methods(demo, client):
    test_client, token, _ = client
    assert test_client.get("/api/v1/auth/me", headers=bearer(token)).status_code == 200
    assert test_client.head("/api/v1/auth/me", headers=bearer(token)).status_code == 200
    options = test_client.options("/api/v1/departments")
    assert options.status_code == 200 and "POST" in options.headers["Allow"]
    assert test_client.post("/api/v1/no-such-route", json={}).status_code == 404
    assert test_client.put("/api/v1/departments", json={}).status_code == 405


def test_a_new_write_route_is_blocked_by_default(demo):
    demo.add_url_rule("/api/v1/new-feature", "new_feature", lambda: "written", methods=["POST"])
    assert _blocked(demo.test_client().post("/api/v1/new-feature"))


def test_login_refresh_and_logout_still_work(demo, client):
    test_client = client[0]
    login = test_client.post("/api/v1/auth/login", json=LOGIN)
    assert login.status_code == 200
    refreshed = test_client.post("/api/v1/auth/refresh", headers=CSRF)
    assert refreshed.status_code == 200
    token = refreshed.get_json()["accessToken"]
    assert test_client.post("/api/v1/auth/logout", headers={**CSRF, **bearer(token)}).status_code == 200
    assert test_client.post("/api/v1/auth/refresh", headers=CSRF).status_code == 401


def test_allowed_writes_keep_role_and_tenant_checks(app, client):
    test_client, admin_token, other_employee = client
    with app.app_context():
        add_user(tenant(), "staff@example.test", "employee")
        db.session.commit()
    login = test_client.post("/api/v1/auth/login",
                             json={"email": "staff@example.test", "password": TEST_PASSWORD})
    staff = bearer(login.get_json()["accessToken"])
    requests = [("patch", "/api/v1/leave-requests/1", staff, {"status": "Approved"}),
                ("post", f"/api/v1/employees/{other_employee}/goals", bearer(admin_token),
                 {"title": "Cross-tenant goal"})]
    for method, url, headers, payload in requests:
        app.config["DEMO_MODE"] = False
        off = getattr(test_client, method)(url, json=payload, headers=headers)
        app.config["DEMO_MODE"] = True
        on = getattr(test_client, method)(url, json=payload, headers=headers)
        assert off.status_code in (403, 404) and (on.status_code, on.get_json()) == (
            off.status_code, off.get_json()), (url, off.status_code, on.status_code)
