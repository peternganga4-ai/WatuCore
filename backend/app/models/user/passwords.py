"""Password hashing for user accounts."""

from app.core.errors import ValidationError
from app.core.password_policy import MESSAGES, exceeds_bcrypt_limit
from app.extensions import bcrypt


class PasswordMixin:
    """Password hashing for User: bcrypt, never truncated (72-byte limit enforced)."""

    def set_password(self, raw: str) -> None:
        from app.utils.dates import naive_utcnow

        if exceeds_bcrypt_limit(raw):  # never truncate silently; schemas catch this first
            raise ValidationError({"password": [MESSAGES["too_long"]]})
        self.password_hash = bcrypt.generate_password_hash(raw).decode("utf-8")
        self.password_changed_at = naive_utcnow()
        self.must_change_password = False

    def check_password(self, raw: str) -> bool:
        # A password bcrypt cannot hash can never match: answer like any wrong
        # password (no 500), so the response never reveals that the account exists.
        if not self.password_hash or exceeds_bcrypt_limit(raw):
            return False
        return bcrypt.check_password_hash(self.password_hash, raw)
