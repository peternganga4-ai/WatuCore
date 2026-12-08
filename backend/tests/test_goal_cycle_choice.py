"""Who may choose a goal's cycle, and when the default cycle is skipped."""

from datetime import date

import pytest

from app.extensions import db
from app.models import Goal, ReviewCycle
from tests.helpers import add_employee, add_user, bearer, tenant, token_for

GOALS = "/api/v1/performance/goals"


def _setup(app, **dates):
    """HR, a staff member with a login and `dates`, a past inactive H1 and the active H2."""
    with app.app_context():
        org = tenant()
        h1 = ReviewCycle(organisation_id=org.id, name="H1 2026", is_active=False,
                         starts_on=date(2026, 1, 1), ends_on=date(2026, 6, 30))
        h2 = ReviewCycle(organisation_id=org.id, name="H2 2026", is_active=True,
                         starts_on=date(2026, 7, 1), ends_on=date(2026, 12, 31))
        db.session.add_all([h1, h2])
        hr = add_user(org, "hr@choice.test", "hr_manager", add_employee(org, "CH-HR"))
        staff = add_employee(org, "CH-STAFF", **dates)
        me = add_user(org, "staff@choice.test", "employee", staff)
        db.session.commit()
        heads = {"hr": bearer(token_for(hr)), "staff": bearer(token_for(me))}
        return heads, staff.id, h1.id, h2.id


def test_an_employee_cannot_choose_a_past_inactive_cycle(app, client):
    c = client[0]
    heads, staff, h1, h2 = _setup(app)
    for path in (GOALS, f"/api/v1/employees/{staff}/goals"):
        chosen = c.post(path, headers=heads["staff"],
                        json={"title": "Backdated goal", "cycleId": h1, "progress": 100})
        assert chosen.status_code == 403, chosen.get_json()
        assert chosen.get_json()["message"]
    with app.app_context():
        assert db.session.query(Goal).count() == 0
    # Without a cycleId the employee's own goal still joins the active cycle.
    own = c.post(GOALS, headers=heads["staff"], json={"title": "My own goal"})
    assert own.status_code == 201, own.get_json()
    assert own.get_json()["cycleId"] == h2


@pytest.mark.parametrize("dates", [
    {"exit_date": date(2026, 6, 30)},       # left the day before the active cycle began
    {"joining_date": date(2027, 1, 4)},     # joined after the active cycle ended
], ids=["left-before-start", "joined-after-end"])
def test_the_default_cycle_is_skipped_when_dates_rule_it_out(app, client, dates):
    c = client[0]
    heads, staff, _, h2 = _setup(app, **dates)
    made = c.post(GOALS, headers=heads["hr"], json={"title": "Leaver goal", "employeeRef": staff})
    assert made.status_code == 201, made.get_json()
    assert made.get_json()["cycleId"] is None
    listed = c.get(f"{GOALS}?employeeRef={staff}", headers=heads["hr"]).get_json()
    assert [goal["title"] for goal in listed] == ["Leaver goal"]
    # Choosing that same cycle explicitly is still refused.
    explicit = c.post(GOALS, headers=heads["hr"],
                      json={"title": "Chosen goal", "employeeRef": staff, "cycleId": h2})
    assert explicit.status_code == 422, explicit.get_json()
    assert "cycleId" in explicit.get_json()["errors"]


@pytest.mark.parametrize("dates", [
    {"exit_date": date(2026, 9, 30)},       # joining date missing
    {"joining_date": date(2025, 3, 1)},     # exit date missing
    {},                                     # both missing
], ids=["no-joining-date", "no-exit-date", "no-dates"])
def test_missing_dates_keep_the_default_cycle(app, client, dates):
    heads, staff, _, h2 = _setup(app, **dates)
    made = client[0].post(GOALS, headers=heads["hr"],
                          json={"title": "Default goal", "employeeRef": staff})
    assert made.status_code == 201, made.get_json()
    assert made.get_json()["cycleId"] == h2
