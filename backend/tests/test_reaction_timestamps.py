"""Reaction times: stored in UTC, renewed when a reaction is re-added or changed."""

from datetime import datetime, timedelta, timezone

from app.extensions import db
from app.models import AnnouncementReaction, Organisation
from app.services.engagement_service.reactors import company_timezone
from tests.self_service_helpers import call, people  # noqa: F401

LONG_AGO = datetime(2020, 1, 1, 8, 0, tzinfo=timezone.utc)


def _setup(people, app):
    announcement_id = call(people, "hr", "post", "/announcements",
                           json={"title": "Payday", "body": "Friday."}).get_json()["id"]
    path = f"/announcements/{announcement_id}/reaction"
    call(people, "staff", "put", path, json={"reaction": "like"})
    with app.app_context():  # pretend the reaction was made long ago
        db.session.query(AnnouncementReaction).update({"created_at": LONG_AGO})
        db.session.commit()

    def reacted_at():
        data = call(people, "staff", "get", f"/announcements/{announcement_id}/reactions")
        return data.get_json()["reactors"][0]["reactedAt"]
    return path, reacted_at


def test_reaction_time_is_utc_and_kept_when_the_same_reaction_is_sent_again(people, app):
    path, reacted_at = _setup(people, app)
    assert reacted_at() == "2020-01-01T08:00:00Z"
    call(people, "staff", "put", path, json={"reaction": "like"})
    assert reacted_at() == "2020-01-01T08:00:00Z"


def test_removing_and_reacting_again_records_a_new_time(people, app):
    path, reacted_at = _setup(people, app)
    call(people, "staff", "put", path, json={"reaction": None})
    call(people, "staff", "put", path, json={"reaction": "like"})
    renewed = datetime.fromisoformat(reacted_at().replace("Z", "+00:00"))
    assert abs(datetime.now(timezone.utc) - renewed) < timedelta(minutes=5)


def test_changing_the_reaction_records_a_new_time(people, app):
    path, reacted_at = _setup(people, app)
    call(people, "staff", "put", path, json={"reaction": "celebrate"})
    renewed = datetime.fromisoformat(reacted_at().replace("Z", "+00:00"))
    assert renewed > LONG_AGO + timedelta(days=365)


def test_company_time_zone_comes_from_settings_with_a_nairobi_default(app):
    with app.app_context():
        company = Organisation(name="Zone Co", slug="zone-co", settings={"timezone_name": "UTC"})
        assert company_timezone(company) == "UTC"
        company.settings = {"timezone_name": "Mars/Olympus"}
        assert company_timezone(company) == "Africa/Nairobi"
        company.settings = {}
        assert company_timezone(company) == "Africa/Nairobi"
        assert company_timezone(None) == "Africa/Nairobi"
