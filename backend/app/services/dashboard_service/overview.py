"""Reviews, announcements and the combined dashboard overview."""

from datetime import date
from sqlalchemy import func

from app.core.permissions import Permission
from app.extensions import db
from app.models import Announcement, LeaveRequest, PerformanceReview, ReviewCycle
from .operations import attendance_snapshot, leave_snapshot, payroll_snapshot, recruitment_snapshot
from .workforce import birthdays, department_distribution, headcount, headcount_growth


def pending_reviews(organisation_id: int) -> dict:
    cycle = db.session.query(ReviewCycle).filter_by(
        organisation_id=organisation_id, is_active=True,
    ).order_by(ReviewCycle.starts_on.desc()).first()
    if not cycle:
        return {"cycle": None, "pending": 0, "total": 0}
    total = db.session.query(func.count(PerformanceReview.id)).filter(
        PerformanceReview.organisation_id == organisation_id,
        PerformanceReview.cycle_id == cycle.id).scalar() or 0
    pending = db.session.query(func.count(PerformanceReview.id)).filter(
        PerformanceReview.organisation_id == organisation_id,
        PerformanceReview.cycle_id == cycle.id,
        PerformanceReview.status.in_(("Pending", "In Progress"))).scalar() or 0
    return {"cycle": cycle.name, "pending": pending, "total": total}


def announcements(principal, limit: int = 4) -> list[dict]:
    """Live announcements addressed to this caller, for every role: the same
    publication, expiry and audience rules as /announcements (fail closed for
    unknown audiences). Drafts are managed on the announcements page, not here."""
    from app.services.notification_service.audience import visible_to

    query = db.session.query(Announcement).filter(
        Announcement.organisation_id == principal.organisation_id)
    rows = (visible_to(query, principal)
            .order_by(Announcement.pinned.desc(), Announcement.published_on.desc())
            .limit(limit).all())
    return [a.to_dict() for a in rows]


def overview(principal) -> dict:
    """One call that powers the whole dashboard. Widgets the caller's role is
    not allowed to see are simply omitted rather than returned as empty."""
    org_id = principal.organisation_id
    org = principal.user.organisation
    department_id = None if principal.has(Permission.EMPLOYEE_VIEW_ANY) else principal.department_id
    data = {
        "generatedAt": date.today().isoformat(),
        "organisation": {"id": org.id, "name": org.name,
                         "currency": org.setting("currency", "KES")},
        "headcount": headcount(org_id, department_id),
        "attendance": attendance_snapshot(org_id, department_id=department_id),
        "leave": leave_snapshot(org_id, department_id),
        "departments": department_distribution(org_id, department_id),
        "headcountTrend": headcount_growth(org_id, department_id=department_id),
        "birthdays": birthdays(org_id, department_id=department_id),
        "announcements": announcements(principal),
    }

    if principal.has_any(Permission.PAYROLL_VIEW, Permission.PAYSLIP_VIEW_SELF):
        snap = payroll_snapshot(org_id)
        if not principal.has(Permission.PAYROLL_VIEW):
            snap = {k: v for k, v in snap.items() if k in ("period", "status")}
        data["payroll"] = snap
    if principal.has(Permission.RECRUITMENT_VIEW):
        data["recruitment"] = recruitment_snapshot(org_id)
    if principal.has(Permission.PERFORMANCE_VIEW_ANY) and department_id is None:
        data["performance"] = pending_reviews(org_id)
    if principal.employee_id:
        my_pending = db.session.query(func.count(LeaveRequest.id)).filter(
            LeaveRequest.organisation_id == org_id,
            LeaveRequest.employee_id == principal.employee_id,
            LeaveRequest.status == "Pending").scalar() or 0
        data["me"] = {"employeeId": principal.employee_id, "pendingLeave": my_pending}
    return data
