"""Deactivating an employee tells HR, admins and the direct manager, once each, neutrally."""

import pytest

from app.extensions import db
from app.models import Notification
from tests.helpers import add_employee, add_user, bearer, tenant, token_for
from tests.notify_helpers import inbox, recipients, set_in_app

REASON = "Gross misconduct under investigation"


@pytest.fixture()
def staff(app, client):
    with app.app_context():
        org, other = tenant("tenant-a"), tenant("tenant-b")
        hr_emp, mgr_emp = add_employee(org, "HR-1"), add_employee(org, "MGR-1")
        target = add_employee(org, "TGT-1", manager_id=mgr_emp.id)
        of_hr = add_employee(org, "TGT-2", manager_id=hr_emp.id)
        users = {"hr": add_user(org, "hr1@example.test", "hr_manager", employee=hr_emp),
                 "admin2": add_user(org, "admin2@example.test", "company_admin"),
                 "manager": add_user(org, "mgr1@example.test", "dept_manager", employee=mgr_emp),
                 "bystander": add_user(org, "bystander@example.test", "dept_manager"),
                 "target": add_user(org, "tgt1@example.test", "employee", employee=target),
                 "tenant_b": add_user(other, "hr-b@example.test", "hr_manager")}
        db.session.commit()
        ids = {k: u.id for k, u in users.items()}
        ids["employee_token"] = token_for(users["target"])
        return ids


def _deactivate(client, token, number="TGT-1"):
    return client[0].post(f"/api/v1/employees/{number}/deactivate", headers=bearer(token),
                          json={"reason": REASON})


def test_hr_admins_and_the_direct_manager_are_told(app, client, staff):
    assert _deactivate(client, client[1]).status_code == 200
    assert recipients(app, "account") == {staff["hr"], staff["admin2"], staff["manager"]}
    # never the acting admin, an unrelated manager, the disabled login or another tenant


def test_someone_qualifying_twice_is_told_once(app, client, staff):
    assert _deactivate(client, client[1], "TGT-2").status_code == 200  # managed by the HR manager
    assert len(inbox(app, staff["hr"])) == 1
    assert staff["manager"] not in recipients(app)


def test_the_message_is_neutral(app, client, staff):
    _deactivate(client, client[1])
    with app.app_context():
        notes = db.session.query(Notification).all()
        texts = {f"{n.title}|{n.body}|{n.link}" for n in notes}
    assert texts == {"Employee deactivated|Emp TGT-1 was deactivated.|/app/employees"}
    assert not any(REASON in text or "@" in text for text in texts)


def test_preferences_are_respected(app, client, staff):
    set_in_app(app, staff["admin2"], system=False)
    _deactivate(client, client[1])
    assert staff["admin2"] not in recipients(app) and staff["hr"] in recipients(app)


def test_refused_deactivations_notify_nobody(app, client, staff):
    assert _deactivate(client, staff["employee_token"]).status_code == 403
    assert _deactivate(client, client[1], "NO-SUCH").status_code == 404
    assert recipients(app) == set()
