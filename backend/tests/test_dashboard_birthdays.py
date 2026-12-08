"""Upcoming birthdays: 29 February falls on 28 February in non-leap years and never crashes."""

from datetime import date

from app.extensions import db
from app.models import Employee
from app.services.dashboard_service import birthdays
from tests.helpers import add_employee, bearer, tenant

LEAP_DAY = date(1996, 2, 29)


def _people(**dobs):
    """Employees in tenant A named by keyword (last name) with the given dates of birth."""
    org = tenant()
    for name, dob in dobs.items():
        add_employee(org, name.upper(), last_name=name, dob=dob, is_active=True)
    db.session.commit()
    return org.id


def _upcoming(app, today, days=30, **dobs):
    with app.app_context():
        return birthdays(_people(**dobs), days=days, today=today)


def test_non_leap_year_before_28_february(app, client):
    assert _upcoming(app, date(2026, 2, 20), leap=LEAP_DAY) == [
        {"name": "Emp leap", "date": "2026-02-28", "days": 8, "department": None}]


def test_non_leap_year_on_28_february_is_today(app, client):
    [row] = _upcoming(app, date(2026, 2, 28), leap=LEAP_DAY)
    assert (row["date"], row["days"]) == ("2026-02-28", 0)


def test_leap_year_keeps_29_february(app, client):
    [row] = _upcoming(app, date(2028, 2, 20), leap=LEAP_DAY)
    assert (row["date"], row["days"]) == ("2028-02-29", 9)


def test_next_year_is_not_a_leap_year(app, client):
    # In a leap year after 29 February the next birthday is in a non-leap year.
    [row] = _upcoming(app, date(2028, 3, 5), days=366, leap=LEAP_DAY)
    assert row["date"] == "2029-02-28"


def test_next_year_is_a_leap_year(app, client):
    [row] = _upcoming(app, date(2027, 12, 15), days=90, leap=LEAP_DAY)
    assert row["date"] == "2028-02-29"


def test_already_passed_in_a_non_leap_year(app, client):
    assert _upcoming(app, date(2026, 3, 1), leap=LEAP_DAY) == []
    with app.app_context():
        [row] = birthdays(tenant().id, days=366, today=date(2026, 3, 1))
    assert (row["date"], row["days"]) == ("2027-02-28", 364)


def test_ordinary_birthdays_and_sorting_are_unchanged(app, client):
    rows = _upcoming(app, date(2026, 6, 1), later=date(1990, 6, 20), sooner=date(1985, 6, 3),
                     outside=date(1992, 8, 1), passed=date(1991, 5, 30))
    assert [(r["name"], r["date"], r["days"]) for r in rows] == [
        ("Emp sooner", "2026-06-03", 2), ("Emp later", "2026-06-20", 19)]
    with app.app_context():
        # Only a display date is computed: the stored date of birth stays 29 February.
        _people(leap=LEAP_DAY)
        birthdays(tenant().id, today=date(2026, 2, 20))
        assert db.session.query(Employee).filter_by(last_name="leap").one().dob == LEAP_DAY


def test_dashboard_summary_and_events_survive_a_29_february_employee(app, client):
    c, admin_token, _ = client
    with app.app_context():
        _people(leap=LEAP_DAY)
    for path in ("/api/v1/dashboard/summary", "/api/v1/dashboard/events"):
        response = c.get(path, headers=bearer(admin_token))
        assert response.status_code == 200, (path, response.get_json())
