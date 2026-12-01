"""The dashboard shows only live announcements addressed to the caller."""

from datetime import date, timedelta

import pytest

from app.extensions import db
from app.models import Announcement, Department
from tests.helpers import bearer, tenant
from tests.leave_helpers import leave_company

TODAY = date.today()
HIDDEN = {"Draft", "Expired", "Future", "Finance only", "Just you", "No reference",
          "Unknown audience", "Other tenant"}


def _add(org, title, audience="all", ref=None, **fields):
    db.session.add(Announcement(organisation_id=org.id, title=title, body="Body", audience=audience,
                                audience_ref=ref, published_on=fields.pop("on", TODAY), **fields))


@pytest.fixture()
def company(app, client):
    tokens = leave_company(app)
    with app.app_context():
        org = tenant()
        ops = db.session.query(Department).filter_by(name="Ops").one().id
        fin = db.session.query(Department).filter_by(name="Finance").one().id
        _add(org, "Everyone")
        _add(org, "Draft", is_published=False)
        _add(org, "Expired", expires_on=TODAY - timedelta(days=1))
        _add(org, "Future", on=TODAY + timedelta(days=3))
        _add(org, "Ops only", "department", str(ops))
        _add(org, "Finance only", "department", str(fin))
        _add(org, "Managers", "role", "dept_manager")
        _add(org, "Just you", "employee", str(tokens["employee_emp"]))
        _add(org, "No reference", "department", None)
        _add(org, "Unknown audience", "everyone", "x")
        _add(tenant("tenant-b"), "Other tenant")
        db.session.commit()
    return tokens


def _dashboard_titles(client, token):
    response = client[0].get("/api/v1/dashboard/summary", headers=bearer(token))
    assert response.status_code == 200
    return {row["title"] for row in response.get_json()["announcements"]}


def test_a_department_manager_sees_only_what_is_addressed_to_them(company, client):
    expected = {"Everyone", "Ops only", "Managers"}
    assert _dashboard_titles(client, company["dept_manager"]) == expected


def test_managers_get_the_recipient_view_not_drafts_or_other_targets(company, client):
    titles = _dashboard_titles(client, company["hr_manager"])
    assert titles == {"Everyone", "Finance only"}
    assert not titles & {"Draft", "Expired", "Future", "Ops only", "Just you", "Other tenant"}


def test_nothing_hidden_ever_appears(company, client):
    for role in ("dept_manager", "other_manager", "hr_manager", "company_admin"):
        visible = _dashboard_titles(client, company[role]) & (HIDDEN - {"Finance only"})
        assert not visible, (role, visible)
