"""Profile photos in private storage.

Anyone who may view the employee record (scope_query rules) may load the
photo; only the employee themselves or HR (EMPLOYEE_UPDATE) may change it.
Images only (PNG/JPEG, checked by signature), at most PHOTO_MAX_BYTES.
"""

from app.core.errors import NotFoundError, PermissionError_
from app.core.permissions import Permission
from app.extensions import db
from app.services.audit_service import audit
from app.services.document_storage import (IMAGE_TYPES, check_upload, discard_file,
                                           get_storage, private_file_response)
from .scoping import resolve_employee

PHOTO_MAX_BYTES = 2 * 1024 * 1024


def _editable(principal, employee_ref):
    employee = resolve_employee(principal, employee_ref)
    if employee.id != principal.employee_id and not principal.has(Permission.EMPLOYEE_UPDATE):
        raise PermissionError_("You can only change your own profile photo.")
    return employee


def set_photo(principal, employee_ref, upload) -> dict:
    employee = _editable(principal, employee_ref)
    _, content_type = check_upload(upload, IMAGE_TYPES)
    storage = get_storage()
    stored = storage.save(upload.stream, PHOTO_MAX_BYTES)
    previous = employee.photo_storage_key
    try:
        employee.photo_storage_key, employee.photo_content_type = stored.key, content_type
        audit("employee.photo_updated", actor=principal.user, resource_type="employee",
              resource_id=employee.id, summary=f"Profile photo updated for {employee.full_name}",
              organisation_id=principal.organisation_id)
        db.session.commit()
    except BaseException:
        db.session.rollback()
        discard_file(storage, stored.key)  # never hides the error being raised
        raise
    if previous:
        # Only after the new photo is committed; a failure here cannot undo that change.
        discard_file(storage, previous)
    return {"hasPhoto": True}


def remove_photo(principal, employee_ref) -> dict:
    employee = _editable(principal, employee_ref)
    previous = employee.photo_storage_key
    employee.photo_storage_key = employee.photo_content_type = None
    audit("employee.photo_removed", actor=principal.user, resource_type="employee",
          resource_id=employee.id, summary=f"Profile photo removed for {employee.full_name}",
          organisation_id=principal.organisation_id)
    db.session.commit()
    if previous:
        # Deleted only after the commit, so a failed change never loses the current photo,
        # and a failed deletion cannot misreport the committed removal.
        discard_file(get_storage(), previous)
    return {"hasPhoto": False}


def photo_response(principal, employee_ref):
    employee = resolve_employee(principal, employee_ref)
    if not employee.photo_storage_key:
        raise NotFoundError("This employee has no profile photo.")
    # Shown inline (no download name); private, no-store, nosniff like documents.
    handle = get_storage(PHOTO_MAX_BYTES).open(employee.photo_storage_key)
    return private_file_response(handle, employee.photo_content_type)
