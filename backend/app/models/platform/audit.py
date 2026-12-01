"""Audit log entries."""

from sqlalchemy import ForeignKey, Index, String
from sqlalchemy.orm import Mapped, mapped_column

from app.extensions import db
from app.models.base import BaseModel


class AuditLog(BaseModel):
    """Append-only record of security-relevant actions.

    organisation_id is nullable because platform-level actions (super_admin
    managing tenants) are not scoped to a tenant.
    """

    __tablename__ = "audit_logs"

    organisation_id: Mapped[int | None] = mapped_column(
        ForeignKey("organisations.id", ondelete="SET NULL"), index=True
    )
    actor_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), index=True)
    actor_name: Mapped[str | None] = mapped_column(String(160))
    actor_role: Mapped[str | None] = mapped_column(String(40))
    action: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    resource_type: Mapped[str | None] = mapped_column(String(60))
    resource_id: Mapped[str | None] = mapped_column(String(40))
    summary: Mapped[str | None] = mapped_column(String(400))
    ip_address: Mapped[str | None] = mapped_column(String(60))
    user_agent: Mapped[str | None] = mapped_column(String(300))
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="success")
    meta: Mapped[dict | None] = mapped_column(db.JSON)

    __table_args__ = (
        Index("ix_audit_org_created", "organisation_id", "created_at"),
    )

    def to_dict(self) -> dict:
        from app.utils.dates import iso

        return {
            "id": self.id,
            "actor": self.actor_name or "System",
            "actorId": self.actor_id,
            "role": self.actor_role,
            "action": self.action,
            "resource": self.resource_type,
            "resourceId": self.resource_id,
            "summary": self.summary,
            "ip": self.ip_address,
            "status": self.status,
            "time": iso(self.created_at),
        }
