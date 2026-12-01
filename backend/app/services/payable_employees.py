"""Who is paid in a payroll run.

Eligibility follows the employment dates, not just today's status:
- joined on or before the last day of the period (future joiners are excluded);
- not exited before the first day of the period (past leavers are excluded);
- still active in a payable status, OR deactivated with an exit date inside or
  after the period, so people who leave mid-period still get that period's pay.
Pay is not prorated for partial periods yet (a separate, approved change).
"""

from datetime import date

from app.extensions import db
from app.models import Employee

PAYABLE_STATUSES = ("Active", "Probation", "On Leave")


def payable_employees(organisation_id: int, period_start: date, period_end: date) -> list[Employee]:
    employed_in_period = db.and_(
        db.or_(Employee.joining_date.is_(None), Employee.joining_date <= period_end),
        db.or_(Employee.exit_date.is_(None), Employee.exit_date >= period_start),
    )
    still_payable = db.and_(Employee.is_active.is_(True), Employee.status.in_(PAYABLE_STATUSES))
    left_during_or_after = db.and_(Employee.is_active.is_(False), Employee.exit_date.isnot(None))
    return (db.session.query(Employee)
            .filter(Employee.organisation_id == organisation_id,
                    Employee.deleted_at.is_(None),
                    employed_in_period,
                    db.or_(still_payable, left_during_or_after))
            .order_by(Employee.employee_number)
            .all())
