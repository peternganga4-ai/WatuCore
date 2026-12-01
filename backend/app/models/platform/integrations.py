"""Integrations and system settings."""

from datetime import datetime
from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.extensions import db
from app.models.base import BaseModel


class Integration(BaseModel):
    """Third-party integration configuration shown on the settings screen.

    Secrets are stored as an opaque reference (never the raw secret), and are
    masked when rendered back to the browser.
    """

    __tablename__ = "integrations"

    organisation_id: Mapped[int | None] = mapped_column(
        ForeignKey("organisations.id", ondelete="CASCADE"), index=True
    )
    key: Mapped[str] = mapped_column(String(60), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    category: Mapped[str] = mapped_column(String(60), nullable=False, default="General")
    description: Mapped[str | None] = mapped_column(Text)
    is_connected: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    secret_reference: Mapped[str | None] = mapped_column(String(200))
    config: Mapped[dict] = mapped_column(db.JSON, nullable=False, default=dict)
    last_synced_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    __table_args__ = (
        UniqueConstraint("organisation_id", "key", name="uq_integration_org_key"),
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "key": self.key,
            "name": self.name,
            "category": self.category,
            "description": self.description,
            "connected": self.is_connected,
            "lastSynced": self.last_synced_at.isoformat() if self.last_synced_at else None,
            "config": {k: v for k, v in (self.config or {}).items() if "secret" not in k.lower()},
        }


class SystemSetting(BaseModel):
    """Key/value platform settings; organisation_id NULL means platform scope."""

    __tablename__ = "system_settings"

    organisation_id: Mapped[int | None] = mapped_column(
        ForeignKey("organisations.id", ondelete="CASCADE"), index=True
    )
    key: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    value: Mapped[str | None] = mapped_column(Text)
    data_type: Mapped[str] = mapped_column(String(20), nullable=False, default="string")
    group_name: Mapped[str] = mapped_column(String(40), nullable=False, default="general")
    description: Mapped[str | None] = mapped_column(String(300))

    __table_args__ = (
        UniqueConstraint("organisation_id", "key", name="uq_setting_org_key"),
    )

    def to_dict(self) -> dict:
        val: object = self.value
        if self.value is not None:
            if self.data_type == "boolean":
                val = self.value.lower() in {"1", "true", "yes", "on"}
            elif self.data_type == "integer":
                try:
                    val = int(self.value)
                except ValueError:
                    val = self.value
            elif self.data_type == "float":
                try:
                    val = float(self.value)
                except ValueError:
                    val = self.value
        return {
            "key": self.key,
            "value": val,
            "type": self.data_type,
            "group": self.group_name,
            "description": self.description,
        }
