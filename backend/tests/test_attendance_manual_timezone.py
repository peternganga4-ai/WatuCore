"""The company's configured time zone, not the server's, decides which day is today.

Expected dates come straight from ZoneInfo, never from company_today(), so these
tests would fail if manual entries went back to the server's date.
"""

from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

import pytest

from app.core.errors import ValidationError
from app.extensions import db
from app.models import Employee, User
from app.services.attendance_service.manual_rules import company_today, validate_manual
from app.services.notification_service import principal_for
from tests.helpers import tenant
from tests.manual_attendance_helpers import post_manual, stored_days
from tests.self_service_helpers import people  # noqa: F401

# UTC+14 and UTC-12 are 26 hours apart, so their dates always differ.
AHEAD, BEHIND = "Pacific/Kiritimati", "Etc/GMT+12"


def _use_zone(app, name):
    with app.app_context():
        organisation = tenant()
        organisation.settings = {**(organisation.settings or {}), "timezone_name": name}
        db.session.commit()


@pytest.mark.parametrize("zone", [AHEAD, BEHIND])
def test_company_today_is_the_date_in_the_configured_zone(app, people, zone):
    _use_zone(app, zone)
    with app.app_context():
        before = datetime.now(ZoneInfo(zone)).date()
        result = company_today(tenant())
        after = datetime.now(ZoneInfo(zone)).date()  # in case midnight passed
    assert result in {before, after}


def test_the_two_zones_give_different_company_dates(app, people):
    _use_zone(app, AHEAD)
    with app.app_context():
        ahead = company_today(tenant())
    _use_zone(app, BEHIND)
    with app.app_context():
        assert company_today(tenant()) < ahead


def test_manual_entry_uses_the_company_date_not_the_servers(app, people):
    ahead_today = datetime.now(ZoneInfo(AHEAD)).date()
    _use_zone(app, BEHIND)  # that date has not arrived yet in UTC-12
    assert post_manual(people, ahead_today).get_json()["errors"]["date"]
    assert stored_days(app, people) == []
    _use_zone(app, AHEAD)
    assert post_manual(people, ahead_today).status_code == 200


@pytest.mark.parametrize("days_back, refused", [(0, False), (60, False), (61, True), (-1, True)])
def test_sixty_day_window_against_a_fixed_today(app, people, days_back, refused):
    fixed = date(2026, 6, 15)
    payload = {"date": fixed - timedelta(days=days_back), "check_in": time(8, 0),
               "check_out": time(17, 0), "note": "  Reader failed  "}
    with app.app_context():
        hr = principal_for(db.session.get(User, people["users"]["hr"]))
        staff = db.session.get(Employee, people["employees"]["staff"])
        if not refused:
            assert validate_manual(hr, staff, payload, today=fixed) == "Reader failed"
            return
        with pytest.raises(ValidationError) as error:
            validate_manual(hr, staff, payload, today=fixed)
        assert list(error.value.errors) == ["date"]
