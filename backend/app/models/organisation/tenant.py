"""The tenant organisation."""

from datetime import date
from sqlalchemy import Boolean, CheckConstraint, Date, Index, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensions import db
from app.models.base import BaseModel
from .defaults import default_settings


class Organisation(BaseModel):
    """A tenant. Every organisation-owned row points back here."""

    __tablename__ = "organisations"

    name: Mapped[str] = mapped_column(String(160), nullable=False)
    slug: Mapped[str] = mapped_column(String(60), nullable=False, unique=True, index=True)
    legal_name: Mapped[str | None] = mapped_column(String(200))
    industry: Mapped[str | None] = mapped_column(String(120))
    kra_pin: Mapped[str | None] = mapped_column(String(30))
    registration_no: Mapped[str | None] = mapped_column(String(60))
    address: Mapped[str | None] = mapped_column(String(300))
    phone: Mapped[str | None] = mapped_column(String(40))
    email: Mapped[str | None] = mapped_column(String(180))
    website: Mapped[str | None] = mapped_column(String(180))
    logo: Mapped[str | None] = mapped_column(String(500))

    plan: Mapped[str] = mapped_column(String(40), nullable=False, default="Trial")
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="Trial")
    health: Mapped[str] = mapped_column(String(30), nullable=False, default="Healthy")
    seats: Mapped[int] = mapped_column(db.Integer, nullable=False, default=25)
    mrr: Mapped[int] = mapped_column(db.Integer, nullable=False, default=0)
    renewal_date: Mapped[date | None] = mapped_column(Date)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    settings: Mapped[dict] = mapped_column(db.JSON, nullable=False, default=default_settings)

    users = relationship("User", back_populates="organisation", cascade="all, delete-orphan")
    employees = relationship("Employee", back_populates="organisation")
    departments = relationship("Department", back_populates="organisation", cascade="all, delete-orphan")

    __table_args__ = (
        CheckConstraint("seats >= 0", name="seats_non_negative"),
        Index("ix_organisations_status", "status"),
    )

    # ---- helpers -------------------------------------------------------
    def setting(self, key: str, default=None):
        return (self.settings or {}).get(key, default)

    def patch_settings(self, patch: dict) -> None:
        """Deep-merge organisation settings so partial saves never wipe siblings."""
        merged = dict(self.settings or {})

        def merge(target: dict, source: dict):
            for k, v in source.items():
                if isinstance(v, dict) and isinstance(target.get(k), dict):
                    merge(target[k], v)
                else:
                    target[k] = v

        merge(merged, patch)
        self.settings = merged

    # ---- serialisation -------------------------------------------------
    def to_dict(self, *, platform: bool = False) -> dict:
        data = {
            "id": self.id,
            "slug": self.slug,
            "name": self.name,
            "legalName": self.legal_name,
            "industry": self.industry,
            "kraPin": self.kra_pin,
            "registrationNo": self.registration_no,
            "address": self.address,
            "phone": self.phone,
            "email": self.email,
            "website": self.website,
            "logo": self.logo,
            "plan": self.plan,
            "status": self.status,
            "seats": self.seats,
            "renewalDate": self.renewal_date.isoformat() if self.renewal_date else None,
            "primaryColor": self.setting("primary_color", "#5B2BEF"),
            "timezone": self.setting("timezone"),
            "currency": self.setting("currency", "KES"),
            "dateFormat": self.setting("date_format", "DD/MM/YYYY"),
        }
        if platform:
            data.update({"mrr": self.mrr, "health": self.health, "isActive": self.is_active})
        return data
