"""Login accounts."""

from datetime import datetime, timezone
from sqlalchemy import Boolean, DateTime, ForeignKey, Index, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel
from .passwords import PasswordMixin
from .serialization import user_to_dict


def _is_future_utc(value: datetime | None) -> bool:
    """Compare timestamps consistently across SQLite and PostgreSQL results."""
    if value is None:
        return False
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value > datetime.now(timezone.utc)


class User(PasswordMixin, BaseModel):
    """A login account. Platform (super admin) users have no organisation.

    Organisation affiliation is enforced here, never taken from a request header.
    """

    __tablename__ = "users"

    organisation_id: Mapped[int | None] = mapped_column(
        ForeignKey("organisations.id", ondelete="CASCADE"), index=True
    )
    employee_id: Mapped[int | None] = mapped_column(
        ForeignKey("employees.id", ondelete="SET NULL"), index=True
    )

    name: Mapped[str] = mapped_column(String(160), nullable=False)
    email: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(40), nullable=False, default="employee")
    title: Mapped[str | None] = mapped_column(String(160))
    phone: Mapped[str | None] = mapped_column(String(40))
    avatar: Mapped[str | None] = mapped_column(String(500))

    status: Mapped[str] = mapped_column(String(30), nullable=False, default="Active")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    email_verified: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    last_login_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    last_login_ip: Mapped[str | None] = mapped_column(String(64))
    failed_login_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    locked_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    password_changed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    must_change_password: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    organisation = relationship("Organisation", back_populates="users")
    employee = relationship("Employee", back_populates="user_account", foreign_keys=[employee_id])
    refresh_tokens = relationship("RefreshToken", back_populates="user", cascade="all, delete-orphan")

    __table_args__ = (
        # Login is global (a super admin has no org), so email stays unique overall.
        UniqueConstraint("email", name="uq_users_email"),
        Index("ix_users_org_role", "organisation_id", "role"),
    )

    # ---- state ---------------------------------------------------------
    @property
    def is_locked(self) -> bool:
        return _is_future_utc(self.locked_until)

    @property
    def can_login(self) -> bool:
        return self.is_active and self.status == "Active" and not self.is_locked

    def to_dict(self, *, include_permissions: bool = True) -> dict:
        """The shape AuthContext stores as `user` (see user_to_dict)."""
        return user_to_dict(self, include_permissions=include_permissions)
