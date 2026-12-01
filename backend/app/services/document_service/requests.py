"""HR requests for documents, and tracking of what is still missing."""

from datetime import date

from app.core.errors import NotFoundError, PermissionError_, ValidationError
from app.core.permissions import Permission
from app.extensions import db
from app.models import DocumentRequest
from app.services.audit_service import audit
from app.utils.dates import naive_utcnow
from .access import target_employee
from .categories import tenant_category
from .notifications import document_requested

OPEN = ("Requested", "Submitted")


def _require_manager(principal):
    if not principal.has(Permission.DOCUMENT_MANAGE):
        raise PermissionError_("Only HR can manage document requests.")


def _row(request, today) -> dict:
    data = request.to_dict()
    # Computed on read, so the overdue flag never goes stale in the database.
    data["overdue"] = bool(request.status == "Requested" and request.due_date
                           and request.due_date < today)
    return data


def request_document(principal, payload: dict) -> dict:
    _require_manager(principal)
    employee = target_employee(principal, payload["employee_id"])
    category = tenant_category(principal.organisation_id, payload["category_id"])
    if payload.get("due_date") and payload["due_date"] < date.today():
        raise ValidationError({"dueDate": ["The due date cannot be in the past."]})
    request = DocumentRequest(organisation_id=principal.organisation_id,
                              employee_id=employee.id, category_id=category.id,
                              note=payload.get("note"), due_date=payload.get("due_date"),
                              requested_by_id=principal.id)
    db.session.add(request)
    db.session.flush()
    audit("document.requested", actor=principal.user, resource_type="document_request",
          resource_id=request.id, organisation_id=principal.organisation_id,
          summary=f"{category.name} document requested from {employee.full_name}")
    document_requested(request, employee, principal.user)
    db.session.commit()
    return _row(request, date.today())


def list_requests(principal, *, employee_ref=None, open_only=False) -> list[dict]:
    """HR sees every request (optionally one employee's); others only their own."""
    query = db.session.query(DocumentRequest).filter_by(
        organisation_id=principal.organisation_id)
    if not principal.has(Permission.DOCUMENT_VIEW_ANY):
        # `or 0` matches nothing: a login without an employee record sees no requests.
        query = query.filter(DocumentRequest.employee_id == (principal.employee_id or 0))
    elif employee_ref is not None:
        query = query.filter_by(employee_id=target_employee(principal, employee_ref).id)
    if open_only:
        query = query.filter(DocumentRequest.status.in_(OPEN))
    today = date.today()
    return [_row(row, today) for row in query.order_by(DocumentRequest.created_at.desc())]


def cancel_request(principal, request_id: int) -> dict:
    _require_manager(principal)
    request = db.session.query(DocumentRequest).filter_by(
        id=request_id, organisation_id=principal.organisation_id).one_or_none()
    if request is None:
        raise NotFoundError("That document request could not be found.")
    # Completed requests are part of the employee's record and stay as they are.
    if request.status not in OPEN:
        raise ValidationError(message=f"A {request.status.lower()} request cannot be cancelled.")
    request.status, request.closed_at = "Cancelled", naive_utcnow()
    audit("document.request_cancelled", actor=principal.user, resource_type="document_request",
          resource_id=request.id, summary=f"Document request #{request.id} cancelled",
          organisation_id=principal.organisation_id)
    db.session.commit()
    return _row(request, date.today())
