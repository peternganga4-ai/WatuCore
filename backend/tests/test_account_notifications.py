"""Role changes, employee links and admin password resets tell the affected user, safely."""

from app.extensions import db
from app.models import Notification
from tests.account_notify_helpers import people
from tests.helpers import bearer
from tests.notify_helpers import inbox, recipients, set_in_app

USERS = "/api/v1/admin/users"
NEW_PASSWORD = {"password": "Reset#Pass2026x"}  # admin-chosen, policy-compliant


def _patch(client, token, user_id, **body):
    return client[0].patch(f"{USERS}/{user_id}", headers=bearer(token), json=body)


def test_a_role_change_tells_the_user_without_naming_the_admin(app, client):
    ids = people(app)
    assert _patch(client, client[1], ids["linked"], role="payroll_officer").status_code == 200
    [note] = inbox(app, ids["linked"])
    assert note.title == "Your role was changed" and note.kind == "security"
    assert "Payroll Officer" in note.body and "Employee" in note.body and "Admin A" not in note.body


def test_same_role_unauthorised_and_self_changes_notify_nobody(app, client):
    ids = people(app)
    assert _patch(client, client[1], ids["linked"], role="employee").status_code == 200
    assert _patch(client, ids["hr"], ids["linked"], role="hr_manager").status_code == 403
    assert recipients(app) == set()


def test_role_change_notices_ignore_preferences(app, client):
    ids = people(app)
    set_in_app(app, ids["linked"], enabled=False)
    _patch(client, client[1], ids["linked"], role="payroll_officer")
    assert len(inbox(app, ids["linked"])) == 1


def test_linking_tells_the_user_without_employee_details(app, client):
    ids = people(app)
    linked = _patch(client, client[1], ids["unlinked"], employeeRef=ids["free_emp"])
    assert linked.status_code == 200
    [note] = inbox(app, ids["unlinked"])
    assert note.title == "Employee profile linked" and note.link == "/app/profile"
    assert "ACC-2" not in note.body and "@" not in note.body


def test_a_refused_link_notifies_nobody(app, client):
    ids = people(app)
    mismatch = _patch(client, client[1], ids["unlinked"], employeeRef=ids["linked_emp"])
    assert mismatch.status_code in (409, 422) and recipients(app) == set()


def test_unlinking_tells_the_user_and_removes_access(app, client):
    ids = people(app)
    assert _patch(client, client[1], ids["linked"], employeeRef=None).status_code == 200
    [note] = inbox(app, ids["linked"])
    assert note.title == "Employee profile unlinked" and "ACC-1" not in note.body
    me = client[0].get("/api/v1/payroll/me", headers=bearer(ids["linked_token"]))
    assert me.get_json() == []
    record = client[0].get(f"/api/v1/employees/{ids['linked_emp']}",
                           headers=bearer(ids["linked_token"]))
    assert record.status_code in (403, 404)


def test_password_reset_tells_the_user_and_never_the_password(app, client):
    ids = people(app)
    reset = client[0].post(f"{USERS}/{ids['linked']}/reset-password", headers=bearer(client[1]),
                           json=NEW_PASSWORD)
    assert reset.status_code == 200
    temporary = NEW_PASSWORD["password"]
    [note] = inbox(app, ids["linked"])
    assert note.title == "Your password was reset" and note.kind == "security"
    assert temporary not in f"{note.title} {note.body} {note.link}"
    assert "password=" not in note.link and "token" not in note.body.lower()


def test_failed_password_resets_notify_nobody(app, client):
    ids = people(app)
    missing = client[0].post(f"{USERS}/999999/reset-password", headers=bearer(client[1]),
                             json=NEW_PASSWORD)
    assert missing.status_code == 404
    refused = client[0].post(f"{USERS}/{ids['linked']}/reset-password", headers=bearer(ids["hr"]),
                             json=NEW_PASSWORD)
    assert refused.status_code == 403
    with app.app_context():
        assert db.session.query(Notification).count() == 0
