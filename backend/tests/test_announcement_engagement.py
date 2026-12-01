"""Reactions, read and acknowledgement receipts, controls and statistics."""

from tests.self_service_helpers import call, people  # noqa: F401


def _announcement(people, **extra):
    body = {"title": "New leave policy", "body": "Please read the policy.", **extra}
    return call(people, "hr", "post", "/announcements", json=body).get_json()["id"]


def test_one_reaction_per_user_that_can_change_or_be_removed(people):
    announcement_id = _announcement(people)
    path = f"/announcements/{announcement_id}/reaction"
    call(people, "staff", "put", path, json={"reaction": "like"})
    changed = call(people, "staff", "put", path, json={"reaction": "celebrate"}).get_json()
    assert changed["mine"] == "celebrate" and changed["counts"]["like"] == 0
    assert changed["counts"]["celebrate"] == 1
    assert call(people, "staff", "put", path, json={"reaction": "angry"}).status_code == 422
    removed = call(people, "staff", "put", path, json={"reaction": None}).get_json()
    assert removed["mine"] is None and removed["counts"]["celebrate"] == 0


def test_switching_interactions_off_blocks_comments_and_reactions(people):
    announcement_id = _announcement(people, interactionsEnabled=False)
    assert call(people, "staff", "put", f"/announcements/{announcement_id}/reaction",
                json={"reaction": "like"}).status_code == 409
    assert call(people, "staff", "post", f"/announcements/{announcement_id}/comments",
                json={"body": "Hello"}).status_code == 409
    call(people, "hr", "patch", f"/announcements/{announcement_id}",
         json={"interactionsEnabled": True})
    assert call(people, "staff", "put", f"/announcements/{announcement_id}/reaction",
                json={"reaction": "like"}).status_code == 200


def test_acknowledgement_is_recorded_once_and_reported_to_managers(people):
    announcement_id = _announcement(people, requiresAcknowledgement=True)
    first = call(people, "staff", "post", f"/announcements/{announcement_id}/acknowledge")
    again = call(people, "staff", "post", f"/announcements/{announcement_id}/acknowledge")
    assert first.get_json()["acknowledgedAt"] == again.get_json()["acknowledgedAt"]
    report = call(people, "hr", "get", f"/announcements/{announcement_id}/acknowledgements")
    rows = {row["userRef"]: row for row in report.get_json()}
    assert rows[people["users"]["staff"]]["acknowledgedAt"] is not None
    assert rows[people["users"]["colleague"]]["acknowledgedAt"] is None
    assert people["users"]["outsider"] not in rows
    assert call(people, "staff", "get",
                f"/announcements/{announcement_id}/acknowledgements").status_code == 403


def test_acknowledging_requires_the_announcement_to_ask_for_it(people):
    announcement_id = _announcement(people)
    assert call(people, "staff", "post",
                f"/announcements/{announcement_id}/acknowledge").status_code == 422
    assert call(people, "staff", "post",
                f"/announcements/{announcement_id}/read").get_json()["readAt"]


def test_engagement_statistics_are_for_managers_only(people):
    announcement_id = _announcement(people, requiresAcknowledgement=True)
    call(people, "staff", "post", f"/announcements/{announcement_id}/comments",
         json={"body": "Thanks", "visibility": "private"})
    call(people, "staff", "post", f"/announcements/{announcement_id}/acknowledge")
    stats = call(people, "hr", "get", f"/announcements/{announcement_id}/engagement").get_json()
    assert (stats["privateReplies"], stats["acknowledged"], stats["reads"]) == (1, 1, 1)
    assert stats["publicComments"] == 0 and stats["audience"] >= 5
    assert call(people, "staff", "get",
                f"/announcements/{announcement_id}/engagement").status_code == 403


def test_announcements_report_their_engagement_settings(people):
    announcement_id = _announcement(people, requiresAcknowledgement=True)
    rows = call(people, "staff", "get", "/announcements").get_json()
    row = next(item for item in rows if item["id"] == announcement_id)
    assert row["requiresAcknowledgement"] is True and row["interactionsEnabled"] is True
