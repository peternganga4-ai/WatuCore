"""Platform metrics and revenue trend."""

from datetime import date
from sqlalchemy import func

from app.extensions import db
from app.models import Employee, Organisation, Subscription, User


def platform_metrics() -> dict:
    organisations = db.session.query(Organisation).all()
    subscriptions = db.session.query(Subscription).all()
    active_customers = len([o for o in organisations if o.status == "Active"])
    # Sums every subscription, trialing ones included; revenue_trend counts active only.
    mrr = sum(s.mrr for s in subscriptions)
    return {
        "organisations": len(organisations),
        "activeCustomers": active_customers,
        "users": db.session.query(func.count(User.id)).scalar() or 0,
        "employees": db.session.query(func.count(Employee.id)).filter(
            Employee.deleted_at.is_(None)).scalar() or 0,
        "mrr": mrr,
        "arr": mrr * 12,
        "paying": len([s for s in subscriptions if s.status == "active"]),
        "trialing": len([s for s in subscriptions if s.status == "trialing"]),
        "generatedAt": date.today().isoformat(),
    }


def revenue_trend(months: int = 12) -> list[dict]:
    """Return recorded recurring revenue; historical months are not fabricated."""
    from datetime import date

    current = date.today()
    amount = db.session.query(func.coalesce(func.sum(Subscription.mrr), 0)).filter(
        Subscription.status == "active").scalar() or 0
    return [{"label": current.strftime("%b"), "month": current.strftime("%Y-%m"),
             "value": int(amount)}]
