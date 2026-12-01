"""`flask purge-expired-sessions` removes only expired rows. In-memory data only."""

from datetime import timedelta

from app.commands.session_cleanup import purge_expired_sessions
from app.extensions import db
from app.models import AccessTokenBlocklist, RefreshToken, User
from app.utils.dates import naive_utcnow


def _seed_sessions(app):
    with app.app_context():
        user_id = db.session.query(User).filter_by(email="admin-a@example.test").one().id
        now = naive_utcnow()
        db.session.add_all([
            RefreshToken(user_id=user_id, jti="expired-refresh",
                         expires_at=now - timedelta(days=1)),
            RefreshToken(user_id=user_id, jti="live-refresh", expires_at=now + timedelta(days=1)),
            RefreshToken(user_id=user_id, jti="revoked-but-live",
                         expires_at=now + timedelta(days=1),
                         revoked_at=now),
            AccessTokenBlocklist(jti="expired-block", token_type="access",
                                 expires_at=now - timedelta(minutes=1)),
            AccessTokenBlocklist(jti="live-block", token_type="access",
                                 expires_at=now + timedelta(minutes=10)),
        ])
        db.session.commit()


def _remaining(app):
    with app.app_context():
        return (sorted(row.jti for row in db.session.query(RefreshToken).all()),
                sorted(row.jti for row in db.session.query(AccessTokenBlocklist).all()))


def test_only_expired_rows_are_deleted(app, client):
    _seed_sessions(app)
    with app.app_context():
        assert purge_expired_sessions() == {"refresh_tokens": 1, "blocklist_entries": 1}
    refresh, blocklist = _remaining(app)
    # A revoked-but-unexpired token is kept: reuse detection still needs it.
    assert refresh == ["live-refresh", "revoked-but-live"]
    assert blocklist == ["live-block"]


def test_cli_command_reports_counts(app, client):
    _seed_sessions(app)
    result = app.test_cli_runner().invoke(args=["purge-expired-sessions"])
    assert result.exit_code == 0
    assert "Deleted 1 expired refresh tokens and 1 expired blocklist entries." in result.output
