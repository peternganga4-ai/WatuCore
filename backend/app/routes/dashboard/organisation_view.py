"""Organisation-wide dashboard endpoints."""

from flask import jsonify
from flask_jwt_extended import jwt_required

from app.core.permissions import Permission, Role
from app.routes.common import int_param
from app.services import dashboard_service
from .blueprint import _principal, bp


@bp.get("/summary")
@bp.get("/hr")
@jwt_required()
def summary():
    principal = _principal()
    if principal.role == Role.EMPLOYEE.value:
        from app.core.errors import PermissionError_
        raise PermissionError_("Use the employee dashboard for your personal data.")
    return jsonify(dashboard_service.overview(principal))


@bp.get("/headcount")
@jwt_required()
def headcount():
    p = _principal()
    department_id = None if p.has(Permission.EMPLOYEE_VIEW_ANY) else p.department_id
    return jsonify(dashboard_service.department_distribution(p.organisation_id, department_id))


@bp.get("/employment-mix")
@jwt_required()
def employment_mix():
    p = _principal()
    from app.extensions import db
    from app.models import Employee
    from sqlalchemy import func

    rows = db.session.query(Employee.employment_type, func.count(Employee.id)).filter(
        Employee.organisation_id == p.organisation_id, Employee.deleted_at.is_(None)
    )
    if not p.has(Permission.EMPLOYEE_VIEW_ANY):
        rows = rows.filter(Employee.department_id == p.department_id)
    rows = rows.group_by(Employee.employment_type).all()
    return jsonify([{"label": label, "value": count} for label, count in rows])


@bp.get("/activity")
@jwt_required()
def activity():
    p = _principal()
    if not p.has(Permission.AUDIT_VIEW):
        return jsonify([])
    from app.services.audit_service import list_audit_logs
    return jsonify(list_audit_logs(organisation_id=p.organisation_id, page=1, per_page=10)["items"])


@bp.get("/events")
@jwt_required()
def events():
    p = _principal()
    interviews = []
    if p.has(Permission.RECRUITMENT_VIEW):
        from app.services.recruitment_service import upcoming_interviews
        interviews = upcoming_interviews(p.organisation_id, int_param("days", 30))
    items = [{"id": row["id"], "title": f"{row.get('type', 'Interview')} — {row.get('candidate', row.get('applicant', 'Candidate'))}",
              "date": row.get("date"), "type": "Recruitment", "tone": "info"} for row in interviews]
    scoped_department = None if p.has(Permission.EMPLOYEE_VIEW_ANY) else p.department_id
    for person in dashboard_service.birthdays(p.organisation_id, int_param("days", 30), scoped_department):
        items.append({"id": f"birthday-{person['name']}-{person['date']}",
                      "title": f"{person['name']}’s birthday", "date": person["date"],
                      "type": "Birthday", "tone": "success"})
    return jsonify(items)
