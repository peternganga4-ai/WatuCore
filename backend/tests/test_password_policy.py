"""Password policy rules and bcrypt 5 safety at the model level.

The 72-byte limit is about UTF-8 *bytes*, so several cases use multibyte
characters to prove a short-looking password can still be too long.
"""

import bcrypt as bcrypt_library
import pytest

from app.core.errors import ValidationError
from app.core.password_policy import (MESSAGES, generate_temporary_password,
                                      password_policy_errors)
from app.models import User

EXACTLY_72_ASCII = "A!" + "a" * 70
EXACTLY_72_MULTIBYTE = "A!" + "é" * 35  # 2 + 35 × 2 bytes = 72 bytes in 37 characters


@pytest.mark.parametrize("password", ["Watucore#2026", "Abcdefg!", EXACTLY_72_ASCII,
                                      EXACTLY_72_MULTIBYTE])
def test_acceptable_passwords_have_no_errors(password):
    assert password_policy_errors(password) == []


@pytest.mark.parametrize("password", [
    "A!" + "a" * 71,          # 73 ASCII bytes
    "A!" + "é" * 36,          # 74 bytes but only 38 characters
    "A!" + "😀" * 18,          # 74 bytes: each emoji is 4 bytes
])
def test_passwords_over_72_utf8_bytes_are_rejected(password):
    assert MESSAGES["too_long"] in password_policy_errors(password)


@pytest.mark.parametrize("password, broken_rule", [
    ("Ab!cdef", "too_short"),
    ("watucore#2026", "uppercase"),
    ("Watucore2026", "special"),
    ("Watucore 2026", "special"),      # a space is not a special character
    ("Wátucoré2026", "special"),       # accented letters are letters, not special
])
def test_each_rule_is_reported(password, broken_rule):
    assert MESSAGES[broken_rule] in password_policy_errors(password)


def test_every_broken_rule_is_reported_at_once():
    assert len(password_policy_errors("abc")) == 3


def test_generated_temporary_passwords_meet_the_policy_and_differ():
    first, second = generate_temporary_password(), generate_temporary_password()
    assert password_policy_errors(first) == [] and first != second


def test_72_byte_password_round_trips_through_bcrypt():
    user = User(name="U", email="u@example.test", role="employee")
    user.set_password(EXACTLY_72_MULTIBYTE)
    assert user.password_hash.startswith("$2b$")
    assert user.check_password(EXACTLY_72_MULTIBYTE)
    assert not user.check_password(EXACTLY_72_MULTIBYTE[:-1])


def test_oversized_password_is_refused_never_truncated():
    user = User(name="U", email="u@example.test", role="employee")
    with pytest.raises(ValidationError):
        user.set_password(EXACTLY_72_ASCII + "x")
    user.set_password(EXACTLY_72_ASCII)
    # bcrypt alone would ignore byte 73; we must not treat this as a match.
    assert user.check_password(EXACTLY_72_ASCII + "x") is False


def test_installed_bcrypt_matches_the_pinned_version():
    # requirements.txt pins 5.0.0; the limits above were verified against it.
    assert bcrypt_library.__version__ == "5.0.0"
