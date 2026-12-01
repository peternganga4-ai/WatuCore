"""Subscription plans and subscriptions."""

from datetime import date
from sqlalchemy import func

from app.core.errors import ConflictError, NotFoundError
from app.extensions import db
from app.models import Plan, Subscription
from app.services.audit_service import audit
from .organisations import get_organisation


def list_plans() -> list[dict]:
    return [p.to_dict() for p in db.session.query(Plan).order_by(Plan.price_per_employee).all()]


def seeded_plans() -> list[dict]:
    """Pricing shown to the platform operator. These are the public list prices
    configured per deployment, not billing logic."""
    return [
        {"code": "starter", "name": "Starter", "price": 150,
         "description": "Up to 25 employees, core HR and attendance", "cap": 25,
         "features": {"employees": 25, "payroll": False, "recruitment": False}},
        {"code": "growth", "name": "Growth", "price": 250,
         "description": "Up to 200 employees, payroll and leave workflows", "cap": 200,
         "features": {"employees": 200, "payroll": True, "recruitment": True}},
        {"code": "enterprise", "name": "Enterprise", "price": 350,
         "description": "Unlimited employees, multi-entity, priority support", "cap": None,
         "features": {"employees": None, "payroll": True, "recruitment": True}},
    ]


def ensure_plans() -> None:
    # Seeds the price list only once, so the operator's edits are never overwritten.
    if db.session.query(func.count(Plan.id)).scalar():
        return
    for entry in seeded_plans():
        db.session.add(Plan(
            code=entry["code"], name=entry["name"],
            price_per_employee=entry["price"], currency="KES",
            billing_cycle="monthly", employee_cap=entry["cap"],
            features=entry["features"], is_active=True))
    db.session.commit()


def subscribe(organisation_id: int, plan_code: str, seats: int, actor=None) -> dict:
    organisation = get_organisation(organisation_id)
    plan = db.session.query(Plan).filter_by(code=plan_code).one_or_none()
    if not plan:
        raise NotFoundError("That plan could not be found.")
    # A cap of None means unlimited seats.
    if plan.employee_cap and seats > plan.employee_cap:
        raise ConflictError(f"The {plan.name} plan supports up to {plan.employee_cap} seats.")

    subscription = db.session.query(Subscription).filter_by(
        organisation_id=organisation.id).one_or_none()
    if subscription is None:
        subscription = Subscription(organisation_id=organisation.id, status="active", seats=seats)
        db.session.add(subscription)
    subscription.plan_id = plan.id
    subscription.status = "active"
    subscription.seats = seats
    # Per-seat pricing: monthly recurring revenue is the seat price times seats.
    subscription.mrr = plan.price_per_employee * seats
    # Billing periods are calendar months.
    subscription.current_period_start = date.today().replace(day=1)
    subscription.current_period_end = date(date.today().year + 1, 1, 1) if date.today().month == 12 \
        else date(date.today().year, date.today().month + 1, 1)
    organisation.seats = seats

    audit("platform.subscription_changed", actor=actor, resource_type="subscription",
          resource_id=subscription.id,
          summary=f"{organisation.name} subscribed to {plan.name} ({seats} seats)",
          organisation_id=organisation.id)
    db.session.commit()
    return subscription.to_dict()
