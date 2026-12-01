"""Who reacted to an announcement: grouping, privacy, tenant isolation and live updates."""

import io

from tests.self_service_helpers import PNG, call, people  # noqa: F401

FIELDS = {"id", "name", "reaction", "reactedAt", "isMe", "photoEmployeeId"}


def _announcement(people):
    body = {"title": "Town hall", "body": "Friday at ten."}
    return call(people, "hr", "post", "/announcements", json=body).get_json()["id"]


def _react(people, who, announcement_id, reaction):
    return call(people, who, "put", f"/announcements/{announcement_id}/reaction",
                json={"reaction": reaction})


def _reactors(people, who, announcement_id):
    return call(people, who, "get", f"/announcements/{announcement_id}/reactions")


def test_reactors_are_grouped_newest_first_and_carry_only_display_fields(people):
    announcement_id = _announcement(people)
    _react(people, "staff", announcement_id, "like")
    _react(people, "colleague", announcement_id, "celebrate")
    _react(people, "hr", announcement_id, "like")
    data = _reactors(people, "staff", announcement_id).get_json()
    assert data["total"] == 3 and data["mine"] == "like"
    assert data["counts"] == {"like": 2, "celebrate": 1, "support": 0, "insightful": 0}
    assert data["timezone"] == "Africa/Nairobi"
    assert all(set(person) == FIELDS for person in data["reactors"])
    mine = [person for person in data["reactors"] if person["isMe"]]
    assert len(mine) == 1 and mine[0]["reaction"] == "like"
    assert "@" not in str(data)  # no email addresses anywhere in the payload


def test_list_follows_additions_and_removals_and_handles_nobody(people):
    announcement_id = _announcement(people)
    empty = _reactors(people, "staff", announcement_id).get_json()
    assert empty["total"] == 0 and empty["reactors"] == [] and empty["mine"] is None
    _react(people, "staff", announcement_id, "support")
    assert _reactors(people, "colleague", announcement_id).get_json()["counts"]["support"] == 1
    _react(people, "staff", announcement_id, None)
    assert _reactors(people, "colleague", announcement_id).get_json()["total"] == 0


def test_other_tenants_and_unknown_announcements_get_not_found(people):
    announcement_id = _announcement(people)
    _react(people, "staff", announcement_id, "like")
    assert _reactors(people, "outsider", announcement_id).status_code == 404
    assert _reactors(people, "staff", 999999).status_code == 404
    assert call(people, "staff", "get", "/announcements/abc/reactions").status_code == 404
    assert people["client"].get(f"/api/v1/announcements/{announcement_id}/reactions"
                                ).status_code == 401


def test_photo_reference_only_when_the_viewer_may_already_see_that_photo(people):
    announcement_id = _announcement(people)
    call(people, "staff", "put", f"/employees/{people['employees']['staff']}/photo",
         data={"file": (io.BytesIO(PNG), "me.png")}, content_type="multipart/form-data")
    _react(people, "staff", announcement_id, "like")

    def photo_seen_by(who):
        return _reactors(people, who, announcement_id).get_json()["reactors"][0]["photoEmployeeId"]

    assert photo_seen_by("hr") == people["employees"]["staff"]
    assert photo_seen_by("staff") == people["employees"]["staff"]
    assert photo_seen_by("ops_manager") == people["employees"]["staff"]  # same department
    assert photo_seen_by("colleague") is None  # initials only: no access to the record
    assert photo_seen_by("sales_manager") is None
