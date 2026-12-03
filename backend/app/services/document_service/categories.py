"""Document categories per organisation."""

from sqlalchemy import func

from app.core.errors import NotFoundError, ValidationError
from app.extensions import db
from app.models import DocumentCategory
from app.services.audit_service import audit

# Created with the organisation (seed_default_categories). Only "Certificate"
# and "Other" accept employee uploads without an HR request.
DEFAULT_CATEGORIES = (
    ("Contract", False), ("Identity", False), ("Certificate", True),
    ("Benefits", False), ("Policy", False), ("Other", True),
)


def seed_default_categories(organisation_id: int) -> int:
    """Called when an organisation is created (seed_org_defaults); flushes, never commits."""
    exists = db.session.query(DocumentCategory.id).filter_by(
        organisation_id=organisation_id).first()
    if exists is not None:
        return 0
    db.session.add_all(DocumentCategory(organisation_id=organisation_id, name=name,
                                        employee_uploadable=uploadable)
                       for name, uploadable in DEFAULT_CATEGORIES)
    db.session.flush()
    return len(DEFAULT_CATEGORIES)


def list_categories(principal) -> list[dict]:
    # A read never writes; the platform account has no organisation and sees none.
    if not principal.organisation_id:
        return []
    rows = db.session.query(DocumentCategory).filter_by(
        organisation_id=principal.organisation_id).order_by(DocumentCategory.name)
    return [row.to_dict() for row in rows]


def tenant_category(organisation_id: int, category_id, *, active=True) -> DocumentCategory:
    category = db.session.query(DocumentCategory).filter_by(
        id=category_id, organisation_id=organisation_id).one_or_none()
    if category is None or (active and not category.is_active):
        raise ValidationError({"categoryId": ["Choose a valid document category."]})
    return category


def save_category(principal, payload: dict, category_id: int | None = None) -> dict:
    """Create (no id) or update a category; names are unique per organisation."""
    name = payload.get("name")
    if name is not None:
        clash = db.session.query(DocumentCategory.id).filter(
            DocumentCategory.organisation_id == principal.organisation_id,
            func.lower(DocumentCategory.name) == name.lower(),
            DocumentCategory.id != (category_id or 0)).first()
        if clash:
            raise ValidationError({"name": ["A category with that name already exists."]})
    if category_id is None:
        category = DocumentCategory(organisation_id=principal.organisation_id)
        db.session.add(category)
    else:
        category = db.session.query(DocumentCategory).filter_by(
            id=category_id, organisation_id=principal.organisation_id).one_or_none()
        if category is None:
            raise NotFoundError("That category could not be found.")
    for field, value in payload.items():
        setattr(category, field, value)
    db.session.flush()
    audit("document_category.saved", actor=principal.user, resource_type="document_category",
          resource_id=category.id, summary=f"Document category {category.name} saved",
          organisation_id=principal.organisation_id)
    db.session.commit()
    return category.to_dict()
