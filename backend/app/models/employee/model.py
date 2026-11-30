from datetime import date

from sqlalchemy import Boolean, CheckConstraint, Date, ForeignKey, Index, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensions import db
from app.models.base import BaseModel
from app.models.employee.personal_fields import (EmployeeCompensationFields,
                                                 EmployeePersonalFields)
from app.models.employee.serialization import employee_to_dict

EMPLOYMENT_TYPES = ("Full-time", "Part-time", "Contract", "Internship")
EMPLOYMENT_STATUSES = ("Active", "Probation", "On Leave", "Suspended", "Deactivated")


class Employee(EmployeePersonalFields, EmployeeCompensationFields, BaseModel):
    """An employee record. Always owned by exactly one organisation.

    Soft-delete rule: employees are never hard-deleted (payroll, leave and audit
    history must survive), they are *deactivated* — status='Deactivated' and
    is_active=False. `deleted_at` marks a deletion request awaiting purge.
    """

    __tablename__ = "employees"

    organisation_id: Mapped[int] = mapped_column(
        ForeignKey("organisations.id", ondelete="CASCADE"), nullable=False, index=True
    )

    # Identity. Personal/statutory/emergency columns: EmployeePersonalFields;
    # pay and bank columns: EmployeeCompensationFields (same employees table).
    employee_number: Mapped[str] = mapped_column(String(40), nullable=False)
    first_name: Mapped[str] = mapped_column(String(80), nullable=False)
    last_name: Mapped[str] = mapped_column(String(80), nullable=False)
    email: Mapped[str] = mapped_column(String(180), nullable=False)
    phone: Mapped[str | None] = mapped_column(String(40))

    # Employment
    department_id: Mapped[int | None] = mapped_column(
        ForeignKey("departments.id", ondelete="RESTRICT"), index=True
    )
    position_id: Mapped[int | None] = mapped_column(
        ForeignKey("positions.id", ondelete="SET NULL"), index=True
    )
    position_title: Mapped[str | None] = mapped_column(String(160))
    employment_type: Mapped[str] = mapped_column(String(30), nullable=False, default="Full-time")
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="Probation")
    joining_date: Mapped[date | None] = mapped_column(Date)
    probation_end: Mapped[date | None] = mapped_column(Date)
    exit_date: Mapped[date | None] = mapped_column(Date)
    contract_type: Mapped[str | None] = mapped_column(String(60))
    manager_id: Mapped[int | None] = mapped_column(
        ForeignKey("employees.id", ondelete="SET NULL"), index=True
    )
    manager_name: Mapped[str | None] = mapped_column(String(160))
    location: Mapped[str | None] = mapped_column(String(160))

    skills: Mapped[dict | None] = mapped_column(db.JSON)
    notes: Mapped[str | None] = mapped_column(Text)
    avatar: Mapped[str | None] = mapped_column(String(500))
    score: Mapped[float | None] = mapped_column(db.Float)

    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    deleted_at = mapped_column(db.DateTime(timezone=True))

    organisation = relationship("Organisation", back_populates="employees")
    department = relationship("Department", back_populates="employees", foreign_keys=[department_id])
    position = relationship("Position", back_populates="employees")
    manager = relationship("Employee", remote_side="Employee.id", foreign_keys=[manager_id], post_update=True)
    user_account = relationship(
        "User", back_populates="employee", foreign_keys="User.employee_id", uselist=False
    )

    attendance = relationship("AttendanceRecord", back_populates="employee", cascade="all, delete-orphan")
    leave_requests = relationship("LeaveRequest", back_populates="employee",
                                  foreign_keys="LeaveRequest.employee_id", cascade="all, delete-orphan")
    leave_balances = relationship("LeaveBalance", back_populates="employee", cascade="all, delete-orphan")

    __table_args__ = (
        UniqueConstraint("organisation_id", "employee_number", name="uq_employee_org_number"),
        UniqueConstraint("organisation_id", "email", name="uq_employee_org_email"),
        Index("ix_employees_org_status", "organisation_id", "status"),
        Index("ix_employees_org_dept", "organisation_id", "department_id"),
        Index("ix_employees_name", "last_name", "first_name"),
        CheckConstraint("basic_salary >= 0", name="basic_salary_non_negative"),
        CheckConstraint("allowances >= 0", name="allowances_non_negative"),
    )

    # ---- derived -------------------------------------------------------
    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}".strip()

    @property
    def department_name(self) -> str | None:
        return self.department.name if self.department else None

    def to_dict(self, *, include_salary: bool = True, summary: bool = False) -> dict:
        """camelCase payload matching src/data/employees.js exactly (see serialization)."""
        return employee_to_dict(self, include_salary=include_salary, summary=summary)
