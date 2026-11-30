"""Departments and positions within an organisation."""

from sqlalchemy import Boolean, CheckConstraint, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensions import db
from app.models.base import BaseModel


class Department(BaseModel):
    __tablename__ = "departments"

    organisation_id: Mapped[int] = mapped_column(
        ForeignKey("organisations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    code: Mapped[str | None] = mapped_column(String(20))
    description: Mapped[str | None] = mapped_column(Text)
    color: Mapped[str] = mapped_column(String(20), nullable=False, default="#5B2BEF")
    head_employee_id: Mapped[int | None] = mapped_column(
        ForeignKey("employees.id", ondelete="SET NULL", use_alter=True, name="fk_departments_head_employee")
    )
    cost_centre: Mapped[str | None] = mapped_column(String(40))
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    organisation = relationship("Organisation", back_populates="departments")
    head = relationship("Employee", foreign_keys=[head_employee_id], post_update=True)
    employees = relationship("Employee", back_populates="department", foreign_keys="Employee.department_id")
    positions = relationship("Position", back_populates="department", cascade="all, delete-orphan")

    __table_args__ = (
        UniqueConstraint("organisation_id", "name", name="uq_department_org_name"),
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "code": self.code,
            "description": self.description,
            "color": self.color,
            "head": self.head.full_name if self.head else None,
            "costCentre": self.cost_centre,
            "isActive": self.is_active,
        }


class Position(BaseModel):
    """Job titles / positions, scoped to an organisation and optionally a department."""

    __tablename__ = "positions"

    organisation_id: Mapped[int] = mapped_column(
        ForeignKey("organisations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    department_id: Mapped[int | None] = mapped_column(
        ForeignKey("departments.id", ondelete="SET NULL"), index=True
    )
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    grade: Mapped[str | None] = mapped_column(String(40))
    min_salary: Mapped[int | None] = mapped_column(db.BigInteger)
    max_salary: Mapped[int | None] = mapped_column(db.BigInteger)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    department = relationship("Department", back_populates="positions")
    employees = relationship("Employee", back_populates="position")

    __table_args__ = (
        UniqueConstraint("organisation_id", "department_id", "title", name="uq_position_org_dept_title"),
        CheckConstraint("min_salary IS NULL OR max_salary IS NULL OR min_salary <= max_salary",
                        name="salary_range_valid"),
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "grade": self.grade,
            "departmentId": self.department_id,
            "department": self.department.name if self.department else None,
            "minSalary": self.min_salary,
            "maxSalary": self.max_salary,
            "isActive": self.is_active,
        }
