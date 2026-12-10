"""Manual attendance rules: refused entries never create or change a day."""

from datetime import time, timedelta

import pytest

from app.extensions import db
from app.models import Employee, LeaveRequest, LeaveType
from tests.helpers import tenant
from tests.manual_attendance_helpers import post_manual, seed_day, stored_days, today, working_day
from tests.self_service_helpers import people  # noqa: F401


@pytest.mark.parametrize("changes", [
    {"checkIn": "09:00", "checkOut": "08:00"}, {"checkIn": "09:00", "checkOut": "09:00"},
    {"checkIn": "22:00", "checkOut": "06:00"}, {"checkIn": "08:00:10", "checkOut": "08:00:50"},
    {"note": None}, {"note": "   "}, {"note": " abcd "},
    *({"status": s} for s in ("Absent", "Holiday", "On Leave", "Present", "Late"))])
def test_invalid_entries_leave_the_existing_day_unchanged(app, people, changes):
    day = today(app) - timedelta(days=3)
    seed_day(app, people, day)
    before = stored_days(app, people)
    assert post_manual(people, day, **changes).status_code == 422
    assert stored_days(app, people) == before


@pytest.mark.parametrize("offset, status", [(-1, 422), (61, 422), (60, 200), (0, 200)])
def test_dates_are_today_or_the_last_sixty_company_days(app, people, offset, status):
    assert post_manual(people, today(app) - timedelta(days=offset)).status_code == status
    assert len(stored_days(app, people)) == (1 if status == 200 else 0)


def test_who_may_enter_and_for_whom(app, people):
    day = today(app) - timedelta(days=2)
    assert post_manual(people, day, employee="hr").status_code == 403  # never their own
    assert post_manual(people, day, who="ops_manager").status_code == 403
    assert post_manual(people, day, who="outsider").status_code == 404  # other tenant
    with app.app_context():
        db.session.get(Employee, people["employees"]["staff"]).is_active = False
        db.session.commit()
    assert post_manual(people, day).status_code == 422
    assert stored_days(app, people) == []


def test_approved_leave_days_are_refused_and_pending_leave_is_not(app, people):
    day = working_day(app)
    with app.app_context():
        annual = LeaveType(organisation_id=tenant().id, name="Annual")
        db.session.add(LeaveRequest(organisation_id=tenant().id, leave_type=annual, days=1,
                                    employee_id=people["employees"]["staff"],
                                    start_date=day, end_date=day, status="Approved"))
        db.session.commit()
    assert post_manual(people, day).get_json()["errors"]["date"]  # 422 with a date error
    assert stored_days(app, people) == []
    with app.app_context():
        db.session.query(LeaveRequest).update({"status": "Pending"})
        db.session.commit()
    assert post_manual(people, day).status_code == 200


def test_valid_entry_overwrites_the_day_with_server_status_and_trimmed_reason(app, people):
    day = today(app) - timedelta(days=3)
    seed_day(app, people, day)
    post_manual(people, day, checkIn="09:30", checkOut="18:00", note="  Client site visit  ")
    assert stored_days(app, people) == [
        (day, time(9, 30), time(18, 0), 8.5, "Late", "Client site visit")]
    record = post_manual(people, day, status="Remote").get_json()["record"]
    assert (record["status"], record["hours"]) == ("Remote", 9.0)


def test_times_are_checked_and_stored_to_the_minute(app, people):
    day = today(app) - timedelta(days=3)
    same_minute = post_manual(people, day, checkIn="08:00:10", checkOut="08:00:50")
    assert same_minute.get_json()["errors"]["checkOut"]
    assert stored_days(app, people) == []  # nothing created
    assert post_manual(people, day, checkIn="08:00:10", checkOut="08:01:00").status_code == 200
    assert stored_days(app, people) == [
        (day, time(8, 0), time(8, 1), 0.02, "Present", "Biometric reader failed")]
