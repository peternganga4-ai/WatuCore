"""Attendance read endpoints: today, overview, trends, calendar, history."""

from flask import jsonify
from flask_jwt_extended import jwt_required

from app.core.permissions import Permission
from app.routes.common import date_param, int_param, require_any
from app.services import attendance_service, auth_service, employee_service
from .blueprint import bp


@bp.get("/today")
@jwt_required()
def today():
    principal = auth_service.current_principal()
    require_any(principal, Permission.ATTENDANCE_CLOCK_SELF, Permission.ATTENDANCE_VIEW_ANY)
    return jsonify(attendance_service.my_today(principal))


@bp.get("/overview")
@jwt_required()
def overview():
    principal = auth_service.current_principal()
    require_any(principal, Permission.ATTENDANCE_CLOCK_SELF, Permission.ATTENDANCE_VIEW_ANY,
                Permission.ATTENDANCE_VIEW_DEPARTMENT)
    if not principal.has_any(Permission.ATTENDANCE_VIEW_ANY, Permission.ATTENDANCE_VIEW_DEPARTMENT):
        today = attendance_service.my_today(principal)
        rows = [today["record"]] if today.get("record") else []
        return jsonify({"date": date_param("date").isoformat() if date_param("date") else None,
                        "summary": {"expected": 1, "present": int(bool(rows and rows[0]["status"] in ("Present", "Late", "Remote"))),
                                    "late": int(bool(rows and rows[0]["status"] == "Late")),
                                    "absent": int(not rows), "onLeave": 0,
                                    "avgHours": rows[0]["hours"] if rows else 0, "rate": 100 if rows else 0},
                        "records": rows, "trend": [], "byDepartment": []})
    return jsonify(attendance_service.overview(principal, date_param("date"), int_param("departmentId")))


@bp.get("/trend")
@jwt_required()
def trend():
    principal = auth_service.current_principal()
    require_any(principal, Permission.ATTENDANCE_VIEW_ANY, Permission.ATTENDANCE_VIEW_DEPARTMENT)
    return jsonify(attendance_service.trend(principal, int_param("days", 7), int_param("departmentId")))


@bp.get("/rate")
@jwt_required()
def rate():
    principal = auth_service.current_principal()
    require_any(principal, Permission.ATTENDANCE_VIEW_ANY, Permission.ATTENDANCE_VIEW_DEPARTMENT)
    return jsonify(attendance_service.rate_trend(principal, int_param("months", 6)))


@bp.get("/calendar")
@jwt_required()
def calendar():
    """Month grid: who was in, late, absent or on leave on each working day."""
    principal = auth_service.current_principal()
    require_any(principal, Permission.ATTENDANCE_VIEW_ANY, Permission.ATTENDANCE_VIEW_DEPARTMENT)
    return jsonify(attendance_service.month_calendar(principal, int_param("month"), int_param("year")))


@bp.get("/<employee_ref>")
@jwt_required()
def history(employee_ref):
    principal = auth_service.current_principal()
    emp = employee_service.resolve_employee(principal, employee_ref)
    if emp.id != principal.employee_id:
        require_any(principal, Permission.ATTENDANCE_VIEW_ANY, Permission.ATTENDANCE_VIEW_DEPARTMENT)
    return jsonify(attendance_service.employee_history(principal, emp.id,
                                                        date_param("start"), date_param("end")))
