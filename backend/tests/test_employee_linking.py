"""Linking logins to employee records on invite and on PATCH."""

from app.extensions import db
from app.models import AuditLog, User
from tests.helpers import add_user, bearer, tenant
from tests.invite_helpers import employee_in_department, invite


def _audits(app, action):
    with app.app_context():
        return [row.summary for row in db.session.query(AuditLog).filter_by(action=action)]


def test_invite_links_the_selected_employee_and_audits_it(app, client, outbox):
    test_client, access, _ = client
    employee_id = employee_in_department(app, "INV-1")
    response = invite(test_client, access, "INV-1@Example.test", employeeRef=employee_id)
    assert response.status_code == 201 and response.get_json()["employeeRef"] == employee_id
    assert any("INV-1" in s for s in _audits(app, "user.invited"))


def test_invite_refuses_mismatch_other_tenant_and_already_linked(app, client, outbox):
    test_client, access, _ = client
    mine = employee_in_department(app, "MINE-1")
    theirs = employee_in_department(app, "THEIRS-1", slug="tenant-b")
    mismatch = invite(test_client, access, "someone-else@example.test", employeeRef=mine)
    assert mismatch.status_code == 422 and "employeeRef" in mismatch.get_json()["errors"]
    other = invite(test_client, access, "theirs-1@example.test", employeeRef=theirs)
    assert other.status_code == 422 and "employeeRef" in other.get_json()["errors"]
    assert invite(test_client, access, "mine-1@example.test", employeeRef=mine).status_code == 201
    again = invite(test_client, access, "mine-1@example.test", employeeRef=mine)
    assert again.status_code in (409, 422)  # email now taken and employee already linked
    assert len(_audits(app, "user.employee_link_refused")) >= 2


def test_department_manager_invite_needs_an_employee_with_a_department(app, client, outbox):
    test_client, access, _ = client
    employee_id = employee_in_department(app, "MGR-1")
    ok = invite(test_client, access, "mgr-1@example.test", "dept_manager", employeeRef=employee_id)
    assert ok.status_code == 201
    assert invite(test_client, access, "x@example.test", "dept_manager").status_code == 422


def _user(app, email="staff@example.test", role="employee"):
    with app.app_context():
        user = add_user(tenant(), email, role)
        db.session.commit()
        return user.id


def _patch(test_client, token, user_id, body):
    return test_client.patch(f"/api/v1/admin/users/{user_id}", headers=bearer(token), json=body)


def test_patch_links_and_unlinks_with_audit(app, client):
    test_client, access, _ = client
    employee_id = employee_in_department(app, "PATCH-1")
    user_id = _user(app, "patch-1@example.test")
    assert _patch(test_client, access, user_id, {"employeeRef": employee_id}).status_code == 200
    assert _patch(test_client, access, user_id, {"employeeRef": None}).status_code == 200
    with app.app_context():
        assert db.session.get(User, user_id).employee_id is None
    assert _audits(app, "user.employee_linked") and _audits(app, "user.employee_unlinked")


def test_patch_refuses_relink_mismatch_cross_tenant_and_manager_unlink(app, client):
    test_client, access, _ = client
    first, second = employee_in_department(app, "REL-1"), employee_in_department(app, "REL-2")
    theirs = employee_in_department(app, "THEIRS-2", slug="tenant-b")
    user_id = _user(app, "rel-1@example.test")
    assert _patch(test_client, access, user_id, {"employeeRef": second}).status_code == 422
    assert _patch(test_client, access, user_id, {"employeeRef": theirs}).status_code == 422
    assert _patch(test_client, access, user_id, {"employeeRef": first}).status_code == 200
    assert _patch(test_client, access, user_id, {"employeeRef": second}).status_code == 409
    assert _patch(test_client, access, user_id, {"role": "dept_manager"}).status_code == 200
    blocked = _patch(test_client, access, user_id, {"employeeRef": None})
    assert blocked.status_code == 422
    both = _patch(test_client, access, user_id, {"role": "employee", "employeeRef": None})
    assert both.status_code == 200
