"""Checks made before any file is stored, so a refused upload leaves nothing behind.

Rules:
- Document managers (HR) may upload any category for any employee in the tenant.
- An employee may upload to their own record only for a category marked
  employee-uploadable, or to answer an open HR request for that category.
- Replacing: an employee may replace only their own Uploaded or Rejected file;
  an Approved document is changed by HR only.
"""

from app.core.errors import PermissionError_, ValidationError
from app.core.permissions import Permission
from app.extensions import db
from app.models import DocumentRequest
from .access import get_document

EMPLOYEE_REPLACEABLE = ("Uploaded", "Rejected")


def open_request(principal, employee, request_id, category):
    if not request_id:
        return None
    request = db.session.query(DocumentRequest).filter_by(
        id=request_id, organisation_id=principal.organisation_id,
        # Locked so two uploads cannot both answer the same request.
        employee_id=employee.id).with_for_update(of=DocumentRequest).one_or_none()
    if request is None or request.status != "Requested":
        raise ValidationError({"requestId": ["That document request is not open."]})
    if request.category_id != category.id:
        raise ValidationError({"categoryId": ["Upload the category the request asks for."]})
    return request


def check_may_upload(principal, employee, category, request) -> bool:
    """Return True when the uploader is a document manager (HR)."""
    if principal.has(Permission.DOCUMENT_MANAGE):
        return True
    if employee.id != principal.employee_id:
        raise PermissionError_("You can only upload documents to your own record.")
    if not (category.employee_uploadable or request is not None):
        raise PermissionError_("HR uploads documents of this category, or requests them.")
    return False


def replaceable(principal, employee, replaces_id, is_manager):
    if not replaces_id:
        return None
    previous = get_document(principal, int(replaces_id), for_update=True)
    if previous.employee_id != employee.id or previous.status == "Replaced":
        raise ValidationError({"replaces": ["That document cannot be replaced."]})
    if not is_manager and previous.status not in EMPLOYEE_REPLACEABLE:
        raise PermissionError_("An approved document can only be replaced by HR.")
    return previous
