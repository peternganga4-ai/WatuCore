"""Refresh-token reuse handling, with a short grace window for concurrent tabs."""

from datetime import datetime, timedelta, timezone

from app.core.errors import TokenError
from app.extensions import db
from app.models import RefreshToken
from app.services.security_events import record_security_event
from app.utils.dates import naive_utcnow

# Two tabs can refresh at the same moment with the same cookie; the slower one
# then presents a token that was rotated a split second earlier. Inside this
# window that is treated as a benign race (the request is refused, nothing
# else happens); outside it, reuse is treated as theft.
ROTATION_GRACE_SECONDS = 20


def _as_naive_utc(moment: datetime) -> datetime:
    if moment.tzinfo is not None:  # PostgreSQL returns aware values, SQLite naive UTC
        moment = moment.astimezone(timezone.utc).replace(tzinfo=None)
    return moment


def reject_reused_token(record, user) -> None:
    """Called for a refresh token that was already revoked. Always raises."""
    age = naive_utcnow() - _as_naive_utc(record.revoked_at)
    if age <= timedelta(seconds=ROTATION_GRACE_SECONDS):
        raise TokenError("Your session was just renewed. Please retry.")

    # Reuse long after rotation: assume the token was stolen and end every
    # session of this user on every device.
    db.session.query(RefreshToken).filter_by(user_id=record.user_id).update(
        {"revoked_at": naive_utcnow()})
    if user is not None:
        record_security_event("auth.refresh_token_reuse", user,
                              "Reused refresh token detected; all sessions ended")
    db.session.commit()
    raise TokenError("This session has been ended for security reasons. Please sign in again.")
