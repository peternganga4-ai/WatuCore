"""One audit row with its allow-listed details, for the company's own audit viewers.

Only the actions in ALLOWED return details, and only the keys named here: whatever
else a row's meta holds is never served. Stored meta is checked before use; a row
whose meta is missing or not in the expected shape returns details None.
"""

import math

from app.core.errors import NotFoundError
from app.extensions import db
from app.models import AuditLog
from app.services.attendance_service.day_snapshot import SNAPSHOT_FIELDS

# action: (a new day may have no "before", whether a "reason" is served)
ALLOWED = {
    "attendance.manual_entry": (True, True),
    "attendance.correction_approved": (False, False),
}


def _plain(item) -> bool:
    """None, text, a whole number or a finite decimal; never a boolean, NaN or infinity."""
    if item is None or isinstance(item, str):
        return True
    if isinstance(item, bool) or not isinstance(item, (int, float)):
        return False
    return isinstance(item, int) or math.isfinite(item)


def _snapshot(value):
    """The eight day fields, or None if the value is not a well-formed snapshot."""
    if not isinstance(value, dict) or not all(field in value for field in SNAPSHOT_FIELDS):
        return None
    day = {field: value[field] for field in SNAPSHOT_FIELDS}
    if not all(_plain(item) for item in day.values()):
        return None
    return day


def details_for(row: AuditLog) -> dict | None:
    rule, meta = ALLOWED.get(row.action), row.meta
    if rule is None or not isinstance(meta, dict):
        return None
    may_be_new, has_reason = rule
    after = _snapshot(meta.get("after"))
    before = _snapshot(meta.get("before"))
    if after is None or (before is None and not (may_be_new and meta.get("before") is None)):
        return None
    details = {"before": before, "after": after}
    if has_reason:
        if not isinstance(meta.get("reason"), str):
            return None
        details["reason"] = meta["reason"]
    return details


def audit_log_detail(principal, log_id: int) -> dict:
    """Looked up by id and the caller's company together; platform rows are never served."""
    company = principal.organisation_id
    row = None if company is None else db.session.query(AuditLog).filter_by(
        id=log_id, organisation_id=company).one_or_none()
    if row is None:
        raise NotFoundError("That audit entry could not be found.")
    return {**row.to_dict(), "details": details_for(row)}
