"""The employee dashboard's leave card, read from the same balances as the leave page."""

from app.extensions import db
from app.models import LeaveBalance, LeaveType
from app.services.leave_service import current_leave_year

# Business rule: "available to request" is the general-purpose Annual leave
# balance. Event-based types (sick, maternity, paternity, compassionate, study)
# apply only when that event happens, so the card used to add every type
# together and showed 161 days for a default company (21+14+7+90+14+5+10).
# Tenants can rename types, so without an Annual type the card shows no
# headline figure rather than guessing; the per-type lines are always returned.
PRIMARY_TYPE_NAMES = ("annual", "annual leave")


def _remaining(balance, leave_type) -> float:
    # A missing balance row means nothing was taken, carried or requested yet:
    # the leave page creates that row with exactly this entitlement.
    if balance is None:
        return float(leave_type.entitlement_days or 0)
    return balance.remaining


def leave_summary(organisation_id: int, employee_id: int) -> dict:
    """Per-type remaining days for the current leave year, plus the Annual figure."""
    year = current_leave_year()
    types = db.session.query(LeaveType).filter_by(
        organisation_id=organisation_id, is_active=True).order_by(LeaveType.name).all()
    balances = {row.leave_type_id: row for row in db.session.query(LeaveBalance).filter_by(
        organisation_id=organisation_id, employee_id=employee_id, leave_year=year)}
    lines = [{"type": leave_type.name, "typeId": leave_type.id,
              "remaining": round(_remaining(balances.get(leave_type.id), leave_type), 1)}
             for leave_type in types]
    primary = next((line for line in lines
                    if line["type"].strip().lower() in PRIMARY_TYPE_NAMES), None)
    return {"leaveBalance": primary["remaining"] if primary else None,
            "leaveBalanceType": primary["type"] if primary else None,
            "leaveYear": year, "leaveBalances": lines}
