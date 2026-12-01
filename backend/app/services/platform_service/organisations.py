"""Tenant organisations for the platform operator."""

from sqlalchemy import func

from app.core.errors import NotFoundError, ValidationError
from app.extensions import db
from app.models import Employee, Organisation, Subscription, User
from app.services.audit_service import audit


def list_organisations(*, q=None, status=None) -> dict:
    query = db.session.query(Organisation)
    if status:
        query = query.filter(Organisation.status == status)
    if q:
        like = f"%{q.strip()}%"
        query = query.filter(db.or_(Organisation.name.ilike(like), Organisation.slug.ilike(like)))
    organisations = query.order_by(Organisation.name).all()

    # Grouped queries for all tenants at once, not one query per tenant.
    headcounts = dict(db.session.query(Employee.organisation_id, func.count(Employee.id))
                      .filter(Employee.deleted_at.is_(None))
                      .group_by(Employee.organisation_id).all())
    subs = {s.organisation_id: s for s in db.session.query(Subscription).all()}

    rows = []
    for org in organisations:
        data = org.to_dict()
        data["employees"] = headcounts.get(org.id, 0)
        subscription = subs.get(org.id)
        data["plan"] = subscription.plan.name if subscription and subscription.plan else "Trial"
        data["subscriptionStatus"] = subscription.status if subscription else "trialing"
        data["mrr"] = subscription.mrr if subscription else 0
        rows.append(data)
    return {"items": rows, "total": len(rows),
            "mrr": sum(r["mrr"] for r in rows),
            "paying": len([r for r in rows if r["subscriptionStatus"] == "active"])}


def get_organisation(organisation_id: int) -> Organisation:
    organisation = db.session.query(Organisation).filter_by(id=organisation_id).one_or_none()
    if not organisation:
        raise NotFoundError("That organisation could not be found.")
    return organisation


def set_organisation_status(organisation_id: int, status: str, actor=None) -> dict:
    if status not in {"Active", "Suspended", "Trial", "Cancelled"}:
        raise ValidationError({"status": ["Status must be Active, Suspended, Trial or Cancelled."]})
    organisation = get_organisation(organisation_id)
    organisation.status = status
    # Suspension also ends live sessions now; sign-in and every request re-check the status.
    if status == "Suspended":
        from app.models import RefreshToken

        user_ids = [u.id for u in db.session.query(User).filter_by(
            organisation_id=organisation.id).all()]
        if user_ids:
            db.session.query(RefreshToken).filter(
                RefreshToken.user_id.in_(user_ids),
                RefreshToken.revoked_at.is_(None)).update({"revoked_at": func.now()},
                                                         synchronize_session=False)
    audit(f"platform.organisation_{status.lower()}", actor=actor,
          resource_type="organisation", resource_id=organisation.id,
          summary=f"Organisation {organisation.name} set to {status}",
          organisation_id=organisation.id)
    db.session.commit()
    return organisation.to_dict()
