"""Accepting an invitation tells the inviter (or the tenant's user managers), once, no secrets."""

from app.extensions import db
from app.models import Notification, User
from tests.helpers import add_user, bearer, tenant, token_for
from tests.invite_helpers import invite
from tests.notify_helpers import inbox, recipients, user_of

ACTIVATE = "/api/v1/auth/activate-invitation"
EMAIL = "invitee@example.test"


def _admins(app):
    """A second tenant-A admin and a tenant-B admin; returns their ids."""
    with app.app_context():
        second = add_user(tenant("tenant-a"), "admin2@example.test", "company_admin")
        other = add_user(tenant("tenant-b"), "admin-b@example.test", "company_admin")
        db.session.commit()
        return second.id, other.id


def _accept(client, outbox, email=EMAIL):
    return client[0].post(ACTIVATE, json={"token": outbox[email], "password": "Invitee#2026"})


def test_the_inviter_alone_is_told(app, client, outbox):
    second, other = _admins(app)
    assert invite(client[0], client[1], EMAIL).status_code == 201
    assert _accept(client, outbox).status_code == 200
    inviter = user_of(app, "admin-a@example.test").id
    assert recipients(app, "account") == {inviter}
    [note] = inbox(app, inviter)
    assert note.title == "Invitation accepted" and note.link == "/app/users"


def test_user_managers_are_told_when_the_inviter_is_gone(app, client, outbox):
    second, other = _admins(app)
    invite(client[0], client[1], EMAIL)
    with app.app_context():
        db.session.query(User).filter_by(email="admin-a@example.test").one().is_active = False
        db.session.commit()
    _accept(client, outbox)
    assert recipients(app, "account") == {second}  # same tenant only, never tenant B


def test_an_inviter_who_lost_user_management_is_replaced_by_current_managers(app, client, outbox):
    second, _ = _admins(app)
    invite(client[0], client[1], EMAIL)
    with app.app_context():
        db.session.query(User).filter_by(email="admin-a@example.test").one().role = "hr_manager"
        db.session.commit()
    _accept(client, outbox)
    assert recipients(app, "account") == {second}


def test_no_secret_or_contact_detail_is_included(app, client, outbox):
    invite(client[0], client[1], EMAIL)
    token = outbox[EMAIL]
    _accept(client, outbox)
    with app.app_context():
        texts = [f"{n.title} {n.body} {n.link}" for n in db.session.query(Notification)]
    assert texts and not any(token in t or EMAIL in t or "token" in t.lower() for t in texts)


def test_resending_notifies_nobody_and_acceptance_is_announced_once(app, client, outbox):
    _admins(app)
    invite(client[0], client[1], EMAIL)
    invitee = user_of(app, EMAIL).id
    resend = client[0].post(f"/api/v1/admin/users/{invitee}/resend-invitation",
                            headers=bearer(client[1]))
    assert resend.status_code == 200 and recipients(app) == set()
    assert _accept(client, outbox).status_code == 200
    assert _accept(client, outbox).status_code == 401  # single-use link
    assert len(inbox(app, user_of(app, "admin-a@example.test").id)) == 1


def test_a_refused_activation_notifies_nobody(app, client, outbox):
    invite(client[0], client[1], EMAIL)
    bad = client[0].post(ACTIVATE, json={"token": "not-a-real-token", "password": "Invitee#2026"})
    assert bad.status_code in (401, 422) and recipients(app) == set()  # refused either way


def test_the_new_user_is_not_told_about_their_own_acceptance(app, client, outbox):
    invite(client[0], client[1], EMAIL)
    _accept(client, outbox)
    with app.app_context():
        assert token_for(db.session.query(User).filter_by(email=EMAIL).one())
    assert inbox(app, user_of(app, EMAIL).id) == []
