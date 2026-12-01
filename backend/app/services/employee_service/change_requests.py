"""Employee requests to change HR-controlled personal details.

Rules:
- Contact details (phone, personal email, address, emergency contact) are
  self-service and change immediately; the fields below need HR approval
  because they feed payroll, statutory filings and identity checks. A bank
  change is the classic payroll-fraud vector, so it is never self-applied.
- The requested value is validated with the same schema HR edits use, both
  when requested and again when approved.
- HR (EMPLOYEE_UPDATE) decides; nobody decides a request for their own record.
"""

from app.core.errors import NotFoundError, PermissionError_, ValidationError
from app.core.permissions import Permission
from app.extensions import db
from app.models import EmployeeChangeRequest
from app.schemas import EmployeeUpdateSchema
from app.schemas.base import load_or_raise
from app.services.audit_service import audit

# API field name -> model attribute
APPROVAL_FIELDS = {
    "firstName": "first_name", "lastName": "last_name", "dob": "dob", "gender": "gender",
    "nationality": "nationality", "nationalId": "national_id", "kraPin": "kra_pin",
    "nssfNumber": "nssf_number", "shaNumber": "sha_number", "bankName": "bank_name",
    "bankAccount": "bank_account",
}
API_NAME = {attribute: name for name, attribute in APPROVAL_FIELDS.items()}


def parsed_value(api_field: str, value):
    """Validate one requested value exactly as an HR edit would."""
    if api_field not in APPROVAL_FIELDS:
        raise ValidationError({"field": ["This detail cannot be changed by request."]})
    data = load_or_raise(EmployeeUpdateSchema(), {api_field: value}, partial=True)
    return data[APPROVAL_FIELDS[api_field]]


def request_change(principal, payload: dict) -> dict:
    employee = principal.employee
    if employee is None:
        raise ValidationError(message="Your account is not linked to an employee record.")
    attribute = APPROVAL_FIELDS.get(payload["field"])
    value = parsed_value(payload["field"], payload.get("value"))
    current = getattr(employee, attribute)
    if current == value:
        raise ValidationError({"value": ["That is already the value on your record."]})
    duplicate = db.session.query(EmployeeChangeRequest.id).filter_by(
        employee_id=employee.id, field=attribute, status="Pending").first()
    if duplicate:
        raise ValidationError({"field": ["You already have a pending request for this detail."]})
    request = EmployeeChangeRequest(
        organisation_id=principal.organisation_id, employee_id=employee.id, field=attribute,
        current_value=None if current is None else str(current),
        requested_value=None if value is None else str(value),
        reason=payload.get("reason"), requested_by_id=principal.id)
    db.session.add(request)
    db.session.flush()
    # The audit names the field only: identity and bank values stay out of the log.
    audit("employee.change_requested", actor=principal.user, resource_type="employee",
          resource_id=employee.id, summary=f"{employee.full_name} requested a change "
          f"to {payload['field']}", organisation_id=principal.organisation_id)
    from .change_notifications import change_requested
    change_requested(request, employee, principal.user)
    db.session.commit()
    return {**request.to_dict(), "field": payload["field"]}


def list_change_requests(principal, status: str | None = None) -> list[dict]:
    query = db.session.query(EmployeeChangeRequest).filter_by(
        organisation_id=principal.organisation_id)
    if not principal.has(Permission.EMPLOYEE_UPDATE):
        query = query.filter_by(employee_id=principal.employee_id or 0)
    if status:
        query = query.filter_by(status=status)
    rows = query.order_by(EmployeeChangeRequest.created_at.desc()).all()
    return [{**row.to_dict(), "field": API_NAME.get(row.field, row.field)} for row in rows]


def own_pending(principal, request_id: int) -> EmployeeChangeRequest:
    request = db.session.query(EmployeeChangeRequest).filter_by(
        id=request_id, organisation_id=principal.organisation_id).one_or_none()
    if request is None or request.employee_id != principal.employee_id:
        raise NotFoundError("That change request could not be found.")
    if request.status != "Pending":
        raise PermissionError_("Only a pending request can be cancelled.")
    return request
