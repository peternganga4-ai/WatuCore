"""Departments and positions."""

from sqlalchemy import func

from app.core.errors import ConflictError, NotFoundError, ValidationError
from app.extensions import db
from app.models import Department, Employee, Position
from app.services.audit_service import audit


# Departments & positions
# ---------------------------------------------------------------------------
def list_departments(organisation_id: int, include_counts=True) -> list[dict]:
    depts = (db.session.query(Department)
             .filter(Department.organisation_id == organisation_id, Department.is_active.is_(True))
             .order_by(Department.name).all())
    counts = {}
    if include_counts:
        rows = (db.session.query(Employee.department_id, func.count(Employee.id))
                .filter(Employee.organisation_id == organisation_id,
                        Employee.deleted_at.is_(None),
                        Employee.is_active.is_(True))
                .group_by(Employee.department_id).all())
        counts = {dept_id: total for dept_id, total in rows}
    result = []
    for dept in depts:
        data = dept.to_dict()
        data["employees"] = counts.get(dept.id, 0)
        result.append(data)
    return result


def _check_head(org_id: int, head_id) -> None:
    """A department head must be an employee of the same organisation."""
    if head_id and not db.session.query(Employee.id).filter_by(
            id=head_id, organisation_id=org_id).first():
        raise ValidationError({"headId": ["Select a head from your organisation."]})


def create_department(principal, payload: dict) -> dict:
    org_id = principal.organisation_id
    if db.session.query(Department.id).filter(
            Department.organisation_id == org_id,
            func.lower(Department.name) == payload["name"].lower()).first():
        raise ConflictError("A department with that name already exists.")
    _check_head(org_id, payload.get("head_employee_id"))
    dept = Department(organisation_id=org_id, **payload)
    dept.name = dept.name.strip()
    db.session.add(dept)
    audit("department.created", actor=principal.user, resource_type="department",
          resource_id=None, summary=f"Department {dept.name} created", organisation_id=org_id)
    db.session.commit()
    data = dept.to_dict()
    data["employees"] = 0
    return data


def update_department(principal, department_id: int, payload: dict) -> dict:
    dept = db.session.query(Department).filter_by(
        id=department_id, organisation_id=principal.organisation_id).one_or_none()
    if not dept:
        raise NotFoundError("That department could not be found.")
    if payload.get("name"):
        clash = db.session.query(Department.id).filter(
            Department.organisation_id == principal.organisation_id,
            func.lower(Department.name) == payload["name"].lower(),
            Department.id != dept.id).first()
        if clash:
            raise ConflictError("A department with that name already exists.")
    _check_head(principal.organisation_id, payload.get("head_employee_id"))
    for key, value in payload.items():
        if hasattr(dept, key) and value is not None:
            setattr(dept, key, value)
    audit("department.updated", actor=principal.user, resource_type="department",
          resource_id=dept.id, summary=f"Department {dept.name} updated",
          organisation_id=principal.organisation_id)
    db.session.commit()
    data = dept.to_dict()
    data["employees"] = db.session.query(func.count(Employee.id)).filter(
        Employee.department_id == dept.id, Employee.deleted_at.is_(None)).scalar()
    return data


def list_positions(organisation_id: int, department_id=None) -> list[dict]:
    query = db.session.query(Position).filter(Position.organisation_id == organisation_id)
    if department_id:
        query = query.filter(Position.department_id == department_id)
    return [p.to_dict() for p in query.order_by(Position.title).all()]
