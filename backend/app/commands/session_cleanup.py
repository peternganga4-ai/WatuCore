"""`flask purge-expired-sessions`: delete session records that can never be used again.

Refresh-token rows and access-token blocklist rows are kept until they expire
(revoked refresh tokens are needed for reuse detection; blocklisted access
tokens must stay blocked until expiry). After expiry they are dead weight.
Schedule daily, e.g. cron: `0 3 * * * cd /srv/watucore/backend && flask purge-expired-sessions`.
Only rows whose expiry time has passed are deleted; nothing else is touched.
"""

import click

from app.extensions import db
from app.models import AccessTokenBlocklist, RefreshToken
from app.utils.dates import naive_utcnow


def purge_expired_sessions(now=None) -> dict:
    """Delete expired refresh tokens and blocklist entries; return the counts."""
    now = now or naive_utcnow()
    refresh = (db.session.query(RefreshToken)
               .filter(RefreshToken.expires_at < now)
               .delete(synchronize_session=False))
    blocklist = (db.session.query(AccessTokenBlocklist)
                 .filter(AccessTokenBlocklist.expires_at < now)
                 .delete(synchronize_session=False))
    db.session.commit()
    return {"refresh_tokens": refresh, "blocklist_entries": blocklist}


def register_session_commands(app) -> None:
    @app.cli.command("purge-expired-sessions")
    def purge_expired_sessions_command():
        """Delete expired refresh tokens and access-token blocklist rows."""
        counts = purge_expired_sessions()
        click.echo(f"Deleted {counts['refresh_tokens']} expired refresh tokens and "
                   f"{counts['blocklist_entries']} expired blocklist entries.")
