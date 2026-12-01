"""HR decisions on employee change requests, and cancellation by the requester."""

from app.core.errors import NotFoundError, PermissionError_, ValidationError
from app.core.permissions import Permission
from app.extensions import db
from app.models import EmployeeChangeRequest
from app.services.audit_service import audit
from app.utils.dates import naive_utcnow
from .change_notifications import change_decided
from .change_requests import API_NAME, own_pending, parsed_value


def decide_change(principal, request_id: int, decision: str, note: str | None) -> dict:
    if not principal.has(Permission.EMPLOYEE_UPDATE):
        raise PermissionError_("Only HR can decide change requests.")
    request = db.session.query(EmployeeChangeRequest).filter_by(
        id=request_id, organisation_id=principal.organisation_id
    ).with_for_update(of=EmployeeChangeRequest).one_or_none()
    if request is None:
        raise NotFoundError("That change request could not be found.")
    if request.employee_id == principal.employee_id:
        raise PermissionError_("Another HR user must decide requests about your own record.")
    if request.status != "Pending":
        raise ValidationError(message=f"This request is already {request.status.lower()}.")
    api_field = API_NAME[request.field]
    request.status = "Approved" if decision == "approve" else "Rejected"
    request.reviewed_by_id, request.reviewed_at = principal.id, naive_utcnow()
    request.review_note = note
    audit(f"employee.change_{request.status.lower()}", actor=principal.user,
          resource_type="employee", resource_id=request.employee_id,
          summary=f"Change request #{request.id} ({api_field}) {request.status.lower()}",
          organisation_id=principal.organisation_id)
    change_decided(request, principal.user)
    if request.status == "Approved":
        from . import update_employee

        # Re-validated now: the record or the rules may have changed since the request.
        value = parsed_value(api_field, request.requested_value)
        update_employee(principal, request.employee_id, {request.field: value})  # commits
    else:
        db.session.commit()
    return {**request.to_dict(), "field": api_field}


def cancel_change(principal, request_id: int) -> dict:
    request = own_pending(principal, request_id)
    request.status = "Cancelled"
    audit("employee.change_cancelled", actor=principal.user, resource_type="employee",
          resource_id=request.employee_id, summary=f"Change request #{request.id} cancelled",
          organisation_id=principal.organisation_id)
    db.session.commit()
    return {**request.to_dict(), "field": API_NAME.get(request.field, request.field)}
