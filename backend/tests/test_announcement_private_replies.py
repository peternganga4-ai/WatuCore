"""Private replies never leak through public endpoints or to colleagues."""

from tests.self_service_helpers import call, notified, people  # noqa: F401


def _announcement(people, **extra):
    body = {"title": "Office move", "body": "We move on Monday.", **extra}
    response = call(people, "hr", "post", "/announcements", json=body)
    assert response.status_code == 201
    return response.get_json()["id"]


def _comment(people, who, announcement_id, body, **extra):
    return call(people, who, "post", f"/announcements/{announcement_id}/comments",
                json={"body": body, **extra})


def test_private_reply_is_absent_from_the_public_comment_list(people):
    announcement_id = _announcement(people)
    _comment(people, "staff", announcement_id, "Great news")
    private = _comment(people, "staff", announcement_id, "My salary question", visibility="private")
    assert private.status_code == 201
    for who in ("staff", "colleague", "hr"):
        rows = call(people, who, "get", f"/announcements/{announcement_id}/comments").get_json()
        assert [row["body"] for row in rows] == ["Great news"]


def test_private_threads_are_visible_only_to_the_starter_and_managers(app, people):
    announcement_id = _announcement(people)
    root = _comment(people, "staff", announcement_id, "Private worry",
                    visibility="private").get_json()
    assert "New private reply to your announcement" in notified(app, people, "hr")
    path = f"/announcements/{announcement_id}/private-replies"
    assert call(people, "colleague", "get", path).get_json() == []
    assert [row["id"] for row in call(people, "staff", "get", path).get_json()] == [root["id"]]
    reply = _comment(people, "hr", announcement_id, "Let's talk", parentId=root["id"])
    assert reply.get_json()["visibility"] == "private"
    assert "New private reply" in notified(app, people, "staff")
    assert len(call(people, "hr", "get", path).get_json()) == 2


def test_a_colleague_cannot_reply_into_someone_elses_private_thread(people):
    announcement_id = _announcement(people)
    root = _comment(people, "staff", announcement_id, "Mine", visibility="private").get_json()
    sneaky = _comment(people, "colleague", announcement_id, "Let me in", parentId=root["id"],
                      visibility="public")
    assert sneaky.status_code == 404


def test_replies_inherit_public_visibility_and_notify_the_commenter(app, people):
    announcement_id = _announcement(people)
    root = _comment(people, "staff", announcement_id, "Where is parking?").get_json()
    reply = _comment(people, "colleague", announcement_id, "Level 2", parentId=root["id"],
                     visibility="private").get_json()
    assert reply["visibility"] == "public" and reply["parentId"] == root["id"]
    assert "New reply to your comment" in notified(app, people, "staff")


def test_people_outside_the_audience_or_tenant_cannot_engage(people):
    ops = call(people, "hr", "get", "/departments").get_json()
    ops_id = next(row["id"] for row in ops if row["name"] == "Ops")
    announcement_id = _announcement(people, audience="department", audienceRef=str(ops_id))
    for who in ("colleague", "outsider"):
        assert call(people, who, "get",
                    f"/announcements/{announcement_id}/comments").status_code == 404
        assert _comment(people, who, announcement_id, "Hi").status_code == 404
    assert _comment(people, "staff", announcement_id, "Hi").status_code == 201


def test_moderators_hide_comments_and_others_see_no_text(people):
    announcement_id = _announcement(people)
    comment = _comment(people, "staff", announcement_id, "Rude remark").get_json()
    path = f"/announcement-comments/{comment['id']}/moderation"
    assert call(people, "staff", "patch", path, json={"hidden": True}).status_code == 403
    assert call(people, "hr", "patch", path, json={"hidden": True}).status_code == 200
    row = call(people, "colleague", "get", f"/announcements/{announcement_id}/comments").get_json()
    assert row[0]["hidden"] is True and row[0]["body"] is None
