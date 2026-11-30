"""Watucore password policy: the single source of truth for new passwords.

Applies when a password is *created or changed* (registration, invitation
activation, password change, admin reset). It is never applied at login, so
existing users whose older passwords predate the policy can still sign in.

The frontend mirrors these rules in `src/utils/passwordPolicy.js` for usability
only; the backend check here is the one that counts.
"""

import secrets
import string

MIN_PASSWORD_LENGTH = 8

# bcrypt only ever uses the first 72 bytes of a password, and bcrypt 5.0.0
# raises ValueError beyond that. We reject longer passwords instead of
# truncating, so what the user typed is exactly what protects the account.
# The limit is in UTF-8 bytes: "é" is 2 bytes and most emoji are 4.
MAX_PASSWORD_BYTES = 72

MESSAGES = {
    "too_short": f"Use at least {MIN_PASSWORD_LENGTH} characters.",
    "too_long": (f"Use at most {MAX_PASSWORD_BYTES} bytes. Accented letters and emoji "
                 "count as more than one byte, so the limit may be fewer characters."),
    "uppercase": "Include at least one uppercase letter (A–Z).",
    "special": "Include at least one special character, such as ! @ # $ % ^ & *.",
}


def exceeds_bcrypt_limit(raw: str) -> bool:
    return len((raw or "").encode("utf-8")) > MAX_PASSWORD_BYTES


def _has_special(raw: str) -> bool:
    # Anything that is not a letter, digit or whitespace counts as special.
    # The frontend uses the matching Unicode-aware rule.
    return any(not char.isalnum() and not char.isspace() for char in raw)


def password_policy_errors(raw: str | None) -> list[str]:
    """Return every rule the password breaks (empty list when it is acceptable)."""
    raw = raw or ""
    errors = []
    if len(raw) < MIN_PASSWORD_LENGTH:
        errors.append(MESSAGES["too_short"])
    if exceeds_bcrypt_limit(raw):
        errors.append(MESSAGES["too_long"])
    if not any(char in string.ascii_uppercase for char in raw):
        errors.append(MESSAGES["uppercase"])
    if not _has_special(raw):
        errors.append(MESSAGES["special"])
    return errors


def generate_temporary_password() -> str:
    """A random password that satisfies the policy, for admin-initiated resets.

    Replaces a former fixed default: a password shared by every reset account
    is effectively public.
    """
    body = secrets.token_urlsafe(18)
    return f"{body}{secrets.choice(string.ascii_uppercase)}{secrets.choice('!@#$%^&*')}"
