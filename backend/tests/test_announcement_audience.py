"""Announcements reach only their audience, only while live, and never cross tenants."""

from datetime import date, timedelta

import pytest

from app.extensions import db
from app.models import Announcement, Department
from tests.helpers import bearer, tenant
from tests.leave_helpers import leave_company

TODAY = date.today()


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


def _titles(client, token):
    response = client[0].get("/api/v1/announcements", headers=bearer(token))
    assert response.status_code == 200
    return {row["title"] for row in response.get_json()}


def test_an_employee_sees_live_items_for_everyone_their_department_and_themselves(company, client):
    assert _titles(client, company["employee"]) == {"Everyone", "Ops only", "Just you"}


def test_role_and_department_targets_are_exact(company, client):
    assert _titles(client, company["dept_manager"]) == {"Everyone", "Ops only", "Managers"}
    assert _titles(client, company["other_manager"]) == {"Everyone", "Finance only", "Managers"}


def test_drafts_expired_future_and_malformed_items_stay_hidden(company, client):
    hidden = {"Draft", "Expired", "Future", "No reference", "Unknown audience", "Other tenant"}
    for role in ("employee", "dept_manager", "other_manager"):
        assert not _titles(client, company[role]) & hidden


def test_announcement_managers_see_their_whole_tenant_but_no_other(company, client):
    titles = _titles(client, company["hr_manager"])
    assert "Draft" in titles and "Finance only" in titles and len(titles) == 10
    assert "Other tenant" not in titles
