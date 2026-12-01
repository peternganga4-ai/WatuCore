"""Brute-force and account-enumeration protection for the login endpoint."""

from datetime import timedelta
from functools import lru_cache
import secrets

from flask import current_app

from app.core.errors import RateLimitedError
from app.core.password_policy import exceeds_bcrypt_limit
from app.extensions import bcrypt, db
from app.services.security_events import record_security_event
from app.utils.dates import naive_utcnow

LOCKED_MESSAGE = "Too many sign-in attempts. Please try again later."


def reject_if_locked(user) -> None:
    """Refuse every attempt on a locked account *before* checking the password.

    Checking afterwards would answer a correct guess differently from a wrong
    one, letting an attacker keep guessing through the lockout. Attempts made
    while locked are not counted, so they cannot extend the lock either.
    """
    if user.is_locked:
        raise RateLimitedError(LOCKED_MESSAGE)


def record_failed_attempt(user) -> None:
    """Count a failed password and lock the account once the limit is reached."""
    user.failed_login_count = (user.failed_login_count or 0) + 1
    if user.failed_login_count >= current_app.config["LOGIN_RATE_LIMIT"]:
        window = timedelta(seconds=current_app.config["LOGIN_RATE_WINDOW"])
        user.locked_until = naive_utcnow() + window
        user.failed_login_count = 0
        record_security_event("auth.account_locked", user,
                              "Account locked after repeated failed password attempts")
    db.session.commit()


@lru_cache(maxsize=4)
def _dummy_hash(rounds: int) -> str:
    # A random throwaway hash at the configured cost; it can never match a real password.
    return bcrypt.generate_password_hash(secrets.token_urlsafe(24), rounds).decode()


def password_matches(user, password: str) -> bool:
    """Check a login password while spending bcrypt time on every path.

    Unknown emails and over-long passwords would otherwise fail instantly,
    and the time difference (~500 ms vs ~5 ms) reveals which emails have
    accounts. They are checked against a dummy hash instead.
    """
    if user is None or exceeds_bcrypt_limit(password):
        rounds = current_app.config.get("BCRYPT_LOG_ROUNDS", 12)
        bcrypt.check_password_hash(_dummy_hash(rounds), "timing-equaliser")
        return False
    return user.check_password(password)
