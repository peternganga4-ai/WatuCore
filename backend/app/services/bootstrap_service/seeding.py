"""Seeding an organisation's defaults."""

from app.core.errors import ConflictError
from app.extensions import db
from app.models import LeaveType, StatutoryScheme
from app.models.payroll import PayrollComponent
from .defaults import DEMO_COMPONENTS, DEMO_LEAVE_TYPES
from .statutory_tables import DEMO_STATUTORY_TABLES


def seed_org_defaults(organisation) -> dict:
    """Idempotently create the statutory tables, leave types and base components
    for an organisation. Safe to call twice."""
    created = {"schemes": 0, "leaveTypes": 0, "components": 0}

    existing_scheme_codes = {
        row[0] for row in db.session.query(StatutoryScheme.code).filter(
            StatutoryScheme.organisation_id == organisation.id,
            StatutoryScheme.is_active.is_(True),
        ).all()
    }
    existing_leaves = {
        row[0].lower() for row in db.session.query(LeaveType.name).filter(
            LeaveType.organisation_id == organisation.id).all()
    }
    existing_components = {
        row[0] for row in db.session.query(PayrollComponent.code).filter(
            PayrollComponent.organisation_id == organisation.id).all()
    }

    for opening in DEMO_STATUTORY_TABLES:
        if opening["code"] in existing_scheme_codes:
            continue
        db.session.add(StatutoryScheme(
            organisation_id=organisation.id,
            version="v1",
            is_active=True,
            **opening,
        ))
        created["schemes"] += 1

    for lt in DEMO_LEAVE_TYPES:
        if lt["name"].lower() in existing_leaves:
            continue
        db.session.add(LeaveType(organisation_id=organisation.id, is_active=True, **lt))
        created["leaveTypes"] += 1

    for comp in DEMO_COMPONENTS:
        if comp["code"] in existing_components:
            continue
        db.session.add(PayrollComponent(organisation_id=organisation.id, enabled=True, **comp))
        created["components"] += 1

    from app.services.document_service.categories import seed_default_categories
    created["documentCategories"] = seed_default_categories(organisation.id)
    db.session.flush()
    return created


def ensure_not_duplicate(model, organisation_id: int, **filters):
    query = db.session.query(model).filter(model.organisation_id == organisation_id)
    for key, value in filters.items():
        query = query.filter(getattr(model, key) == value)
    if query.first():
        raise ConflictError("That record already exists.")
