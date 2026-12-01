"""HR review and removal of employee documents.

Rules: only document managers review or remove; nobody reviews a document on
their own employee record (separation of duties, as for leave). Approving
completes the HR request it answered; rejecting reopens that request.
"""

from app.core.errors import PermissionError_, ValidationError
from app.core.permissions import Permission
from app.extensions import db
from app.models import DocumentRequest
from app.services.audit_service import audit
from app.utils.dates import naive_utcnow
from .access import get_document
from .notifications import document_reviewed


def _managed_document(principal, document_id: int):
    if not principal.has(Permission.DOCUMENT_MANAGE):
        raise PermissionError_("Only HR can review or remove documents.")
    document = get_document(principal, document_id, for_update=True)
    if document.employee_id == principal.employee_id:
        raise PermissionError_("Another HR user must review documents on your own record.")
    return document


def review_document(principal, document_id: int, decision: str, note: str | None) -> dict:
    document = _managed_document(principal, document_id)
    # A replaced version is history; only the current one can be decided.
    if document.status not in ("Uploaded", "Approved", "Rejected"):
        raise ValidationError(message="A replaced document cannot be reviewed.")
    document.status = "Approved" if decision == "approve" else "Rejected"
    document.reviewed_by_id, document.reviewed_at = principal.id, naive_utcnow()
    document.review_note = note
    request = db.session.query(DocumentRequest).filter_by(
        organisation_id=principal.organisation_id, document_id=document.id).one_or_none()
    if request is not None and request.status == "Submitted":
        if document.status == "Approved":
            request.status, request.closed_at = "Completed", naive_utcnow()
        else:
            request.status, request.document_id = "Requested", None
    audit(f"document.{document.status.lower()}", actor=principal.user,
          resource_type="employee_document", resource_id=document.id,
          summary=f"Document #{document.id} {document.status.lower()}",
          organisation_id=principal.organisation_id)
    document_reviewed(document, principal.user)
    db.session.commit()
    return document.to_dict()


def remove_document(principal, document_id: int) -> dict:
    """Hide a document from every list. The file and row are kept for retention
    and audit; permanent purging belongs to a retention policy, not this action."""
    document = _managed_document(principal, document_id)
    document.deleted_at = naive_utcnow()
    audit("document.removed", actor=principal.user, resource_type="employee_document",
          resource_id=document.id, summary=f"Document #{document.id} removed",
          organisation_id=principal.organisation_id)
    db.session.commit()
    return {"message": "Document removed."}
