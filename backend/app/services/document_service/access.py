"""Who may reach which employee's documents.

Rules:
- HR and company admins (DOCUMENT_VIEW_ANY) reach every employee in their tenant.
- Everyone else reaches only their own linked employee record. Department
  managers do not see their team's documents (data minimisation, DPA 2019).
- Employees never see documents HR marked as not visible to them.
- Anything outside these rules is a 404, so other records' existence never leaks.
"""

from app.core.errors import NotFoundError
from app.core.permissions import Permission
from app.extensions import db
from app.models import EmployeeDocument

MISSING = "That document could not be found."


def target_employee(principal, employee_ref):
    from app.services.employee_service import resolve_employee

    employee = resolve_employee(principal, employee_ref)  # tenant-scoped lookup
    if employee.id != principal.employee_id and not principal.has(Permission.DOCUMENT_VIEW_ANY):
        raise NotFoundError("That employee could not be found.")
    return employee


def documents_query(principal, employee_id: int):
    query = db.session.query(EmployeeDocument).filter(
        EmployeeDocument.organisation_id == principal.organisation_id,
        EmployeeDocument.employee_id == employee_id,
        EmployeeDocument.deleted_at.is_(None))
    if not principal.has(Permission.DOCUMENT_VIEW_ANY):
        # Employees see only current versions; replaced files remain as HR history.
        query = query.filter(EmployeeDocument.visible_to_employee.is_(True),
                             EmployeeDocument.status != "Replaced")
    return query


def get_document(principal, document_id: int, *, for_update: bool = False) -> EmployeeDocument:
    query = db.session.query(EmployeeDocument).filter(
        EmployeeDocument.id == document_id,
        EmployeeDocument.organisation_id == principal.organisation_id,
        EmployeeDocument.deleted_at.is_(None))
    if for_update:
        # Locked for decisions and replacements, so concurrent changes cannot overwrite each other.
        query = query.with_for_update(of=EmployeeDocument)
    document = query.one_or_none()
    if document is None:
        raise NotFoundError(MISSING)
    if principal.has(Permission.DOCUMENT_VIEW_ANY):
        return document
    if document.employee_id != principal.employee_id or not document.visible_to_employee:
        raise NotFoundError(MISSING)
    return document


def list_documents(principal, employee_ref) -> list[dict]:
    employee = target_employee(principal, employee_ref)
    rows = documents_query(principal, employee.id).order_by(EmployeeDocument.created_at.desc())
    return [document.to_dict() for document in rows]
