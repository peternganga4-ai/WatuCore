"""Personal, statutory, emergency-contact and compensation columns of an employee.

A declarative mixin (like TimestampMixin): the columns belong to the employees
table exactly as before; they are only defined here to keep the model readable.
"""

from datetime import date

from sqlalchemy import BigInteger, Date, String, Text
from sqlalchemy.orm import Mapped, mapped_column


class EmployeePersonalFields:
    gender: Mapped[str | None] = mapped_column(String(30))
    dob: Mapped[date | None] = mapped_column(Date)
    nationality: Mapped[str | None] = mapped_column(String(80))
    national_id: Mapped[str | None] = mapped_column(String(40))
    kra_pin: Mapped[str | None] = mapped_column(String(30))
    nssf_number: Mapped[str | None] = mapped_column(String(40))
    sha_number: Mapped[str | None] = mapped_column(String(40))
    address: Mapped[str | None] = mapped_column(String(300))
    county: Mapped[str | None] = mapped_column(String(80))
    # Personal email is self-service; the work `email` stays HR-owned.
    personal_email: Mapped[str | None] = mapped_column(String(180))
    # Profile photo in private document storage (random key, served only through
    # an authorised endpoint); `avatar` remains the legacy URL field.
    photo_storage_key: Mapped[str | None] = mapped_column(String(255))
    photo_content_type: Mapped[str | None] = mapped_column(String(60))

    # Emergency contact
    emergency_name: Mapped[str | None] = mapped_column(String(160))
    emergency_relationship: Mapped[str | None] = mapped_column(String(60))
    emergency_phone: Mapped[str | None] = mapped_column(String(40))


class EmployeeCompensationFields:
    # Compensation (bigint: KES amounts exceed int4 comfortably at scale)
    basic_salary: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    allowances: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    salary_frequency: Mapped[str] = mapped_column(String(30), nullable=False, default="Monthly")
    bank_name: Mapped[str | None] = mapped_column(String(120))
    bank_account: Mapped[str | None] = mapped_column(String(60))
    benefits: Mapped[str | None] = mapped_column(Text)
