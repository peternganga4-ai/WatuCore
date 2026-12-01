"""Available reports, permission checks and building a report."""

from datetime import date
import csv
import io

from app.core.errors import PermissionError_, ValidationError
from app.core.permissions import Permission
from app.utils.csv_safety import csv_safe
from .activity_reports import _attendance, _leave, _payroll
from .people_reports import _headcount, _turnover


REPORTS = {
    "headcount": {"title": "Headcount report", "permission": Permission.EMPLOYEE_VIEW_ANY,
                  "department_permission": Permission.EMPLOYEE_VIEW_DEPARTMENT},
    "attendance": {"title": "Attendance report", "permission": Permission.ATTENDANCE_VIEW_ANY,
                   "department_permission": Permission.ATTENDANCE_VIEW_DEPARTMENT},
    "leave": {"title": "Leave report", "permission": Permission.LEAVE_VIEW_ANY,
              "department_permission": Permission.LEAVE_VIEW_DEPARTMENT},
    "payroll": {"title": "Payroll report", "permission": Permission.PAYROLL_VIEW},
    "turnover": {"title": "Turnover report", "permission": Permission.EMPLOYEE_VIEW_ANY,
                 "department_permission": Permission.EMPLOYEE_VIEW_DEPARTMENT},
}


def available_reports(principal) -> list[dict]:
    return [{"key": key, "title": meta["title"]}
            for key, meta in REPORTS.items()
            if principal.has(meta["permission"])
            or (meta.get("department_permission") and principal.has(meta["department_permission"]))]


def _require(principal, key: str):
    if key not in REPORTS:
        raise ValidationError({"report": [f"Unknown report '{key}'."]})
    meta = REPORTS[key]
    if not principal.has(meta["permission"]) and not (
            meta.get("department_permission") and principal.has(meta["department_permission"])):
        raise PermissionError_("Your role cannot export this report.")


def build(principal, key: str, filters: dict | None = None) -> dict:
    """Returns {'title', 'columns', 'rows'} ready for either JSON or CSV."""
    _require(principal, key)
    filters = filters or {}
    org_id = principal.organisation_id
    handler = {"headcount": _headcount, "attendance": _attendance, "leave": _leave,
               "payroll": _payroll, "turnover": _turnover}[key]
    columns, rows = handler(org_id, principal, filters)
    return {"key": key, "title": REPORTS[key]["title"], "columns": columns, "rows": rows,
            "generatedAt": date.today().isoformat(), "count": len(rows)}


def to_csv(report: dict) -> tuple[str, str]:
    """Returns (filename, csv text). UTF-8 with a BOM so Excel opens the
    shilling sign and Kenyan names correctly."""
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow([label for _, label in report["columns"]])
    for row in report["rows"]:
        # Cells are neutralised so employee-entered text cannot run as a formula.
        writer.writerow([csv_safe(row.get(key, "")) for key, _ in report["columns"]])
    filename = f"{report['key']}-report-{date.today().isoformat()}.csv"
    return filename, "\ufeff" + buffer.getvalue()
