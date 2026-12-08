"""cycleId on goals: accepted and returned, checked against tenant and employment dates."""

from datetime import date

import pytest

from app.extensions import db
from app.models import Goal, ReviewCycle
from app.services.performance_service.cycles import INT_COLUMN_MAX
from tests.helpers import add_employee, add_user, bearer, tenant, token_for

GOALS = "/api/v1/performance/goals"
H1, H2 = (date(2026, 1, 1), date(2026, 6, 30)), (date(2026, 7, 1), date(2026, 12, 31))


def _setup(app, **dates):
    """HR and one staff member (with `dates`), own H1/H2 cycles and a foreign cycle."""
    with app.app_context():
        org, other = tenant(), tenant("tenant-b")
        hr = add_user(org, "hr@goalapi.test", "hr_manager", add_employee(org, "GA-HR"))
        staff = add_employee(org, "GA-STAFF", **dates)
        ids = {}
        for owner, name, (start, end) in ((org, "H1", H1), (org, "H2", H2), (other, "B", H1)):
            cycle = ReviewCycle(organisation_id=owner.id, name=name, starts_on=start,
                                ends_on=end, is_active=True)
            db.session.add(cycle)
            db.session.flush()
            ids[name] = cycle.id
        db.session.commit()
        return bearer(token_for(hr)), staff.id, ids


def _post(c, head, staff, cycle, path=GOALS):
    return c.post(path, headers=head, json={"title": "Cycle goal", "employeeRef": staff,
                                           "cycleId": cycle})


def _refused(app, made):
    assert made.status_code == 422, made.get_json()
    assert "cycleId" in made.get_json()["errors"]
    with app.app_context():
        assert db.session.query(Goal).count() == 0


def test_both_post_endpoints_accept_and_return_cycle_id(app, client):
    c = client[0]
    head, staff, ids = _setup(app)
    for path, cycle in ((GOALS, ids["H1"]), (f"/api/v1/employees/{staff}/goals", ids["H2"])):
        made = _post(c, head, staff, cycle, path)
        assert made.status_code == 201, made.get_json()
        assert made.get_json()["cycleId"] == cycle
    listed = c.get(f"{GOALS}?employeeRef={staff}", headers=head).get_json()
    assert sorted(goal["cycleId"] for goal in listed) == sorted([ids["H1"], ids["H2"]])


def test_a_foreign_organisation_cycle_is_refused(app, client):
    head, staff, ids = _setup(app)
    _refused(app, _post(client[0], head, staff, ids["B"]))


@pytest.mark.parametrize("bad", ["abc", "5", 0, -1, 1.5, True, INT_COLUMN_MAX + 1], ids=repr)
def test_malformed_cycle_ids_are_refused(app, client, bad):
    head, staff, _ = _setup(app)
    _refused(app, _post(client[0], head, staff, bad))


@pytest.mark.parametrize("dates, cycle", [
    ({"joining_date": date(2026, 7, 1)}, "H1"),   # joined the day after H1 ended
    ({"exit_date": date(2026, 6, 30)}, "H2"),     # left the day before H2 began
], ids=["joined-after-end", "left-before-start"])
def test_employees_outside_the_cycle_are_refused(app, client, dates, cycle):
    head, staff, ids = _setup(app, **dates)
    _refused(app, _post(client[0], head, staff, ids[cycle]))


@pytest.mark.parametrize("dates, cycle", [
    ({}, "H1"),                                     # no dates known at all
    ({"joining_date": date(2026, 6, 30)}, "H1"),    # joined on H1's last day
    ({"exit_date": date(2026, 7, 1)}, "H2"),        # left on H2's first day
    ({"joining_date": date(2026, 2, 1), "exit_date": None}, "H2"),
], ids=["no-dates", "joined-last-day", "left-first-day", "still-employed"])
def test_missing_or_overlapping_dates_are_allowed(app, client, dates, cycle):
    head, staff, ids = _setup(app, **dates)
    made = _post(client[0], head, staff, ids[cycle])
    assert made.status_code == 201, made.get_json()
    assert made.get_json()["cycleId"] == ids[cycle]


def test_patch_ignores_a_supplied_cycle_id(app, client):
    c = client[0]
    head, staff, ids = _setup(app)
    goal = _post(c, head, staff, ids["H1"]).get_json()["id"]
    edit = c.patch(f"{GOALS}/{goal}", headers=head, json={"cycleId": ids["H2"], "progress": 30})
    assert edit.status_code == 200, edit.get_json()
    assert (edit.get_json()["cycleId"], edit.get_json()["progress"]) == (ids["H1"], 30)
    with app.app_context():
        assert db.session.get(Goal, goal).cycle_id == ids["H1"]
