"""Creating announcements: every audience type, validated against the author's own tenant."""

from datetime import date, timedelta

from app.extensions import db
from app.models import Department
from tests.announce_helpers import department_id, post, stored
from tests.helpers import tenant
from tests.leave_helpers import leave_company


def test_each_audience_type_is_stored_exactly(app, client):
    tokens = leave_company(app)
    cases = {"all": None, "department": department_id(app), "role": "dept_manager",
             "employee": str(tokens["employee_emp"])}
    for audience, ref in cases.items():
        created = post(client, tokens["hr_manager"], audience=audience, audienceRef=ref)
        assert created.status_code == 201, created.get_json()
        body = created.get_json()
        got = (body["audience"], body["audienceRef"], body["status"])
        assert got == (audience, ref, "Published")


def test_everyone_announcements_drop_any_stray_reference(app, client):
    tokens = leave_company(app)
    body = post(client, tokens["hr_manager"], audience="all", audienceRef="42").get_json()
    assert stored(app, body["id"]).audience_ref is None


def test_other_tenant_departments_and_employees_are_refused(app, client):
    tokens = leave_company(app)
    with app.app_context():
        other = Department(organisation_id=tenant("tenant-b").id, name="Elsewhere")
        db.session.add(other)
        db.session.commit()
        other_dept = str(other.id)
    assert post(client, tokens["hr_manager"], audience="department",
                audienceRef=other_dept).status_code == 422
    assert post(client, tokens["hr_manager"], audience="employee",
                audienceRef=str(client[2])).status_code == 422  # tenant B's employee


def test_invalid_roles_audiences_and_references_fail_closed(app, client):
    tokens = leave_company(app)
    hr = tokens["hr_manager"]
    assert post(client, hr, audience="role", audienceRef="super_admin").status_code == 422
    assert post(client, hr, audience="role", audienceRef="boss").status_code == 422
    assert post(client, hr, audience="everyone").status_code == 422
    assert post(client, hr, audience="department", audienceRef="abc").status_code == 422
    assert post(client, hr, audience="employee").status_code == 422
    assert post(client, hr, audience="department", audienceRef="999999").status_code == 422


def test_inactive_employees_cannot_be_targeted(app, client):
    tokens = leave_company(app)
    from app.models import Employee
    with app.app_context():
        db.session.get(Employee, tokens["other_manager_emp"]).is_active = False
        db.session.commit()
    assert post(client, tokens["hr_manager"], audience="employee",
                audienceRef=str(tokens["other_manager_emp"])).status_code == 422


def test_expiry_cannot_be_in_the_past(app, client):
    tokens = leave_company(app)
    yesterday = (date.today() - timedelta(days=1)).isoformat()
    assert post(client, tokens["hr_manager"], expiresOn=yesterday).status_code == 422
    today = post(client, tokens["hr_manager"], expiresOn=date.today().isoformat())
    assert today.status_code == 201 and today.get_json()["status"] == "Published"


def test_only_announcement_managers_can_create(app, client):
    tokens = leave_company(app)
    for role in ("employee", "dept_manager"):
        assert post(client, tokens[role]).status_code == 403, role
