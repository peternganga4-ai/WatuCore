"""Uploading a document: validate, store the file, then record it.

A database row is written only after the file is safely stored, and the file
is removed again if recording it fails, so the metadata never claims a file
that does not exist (and no orphan file is left behind).
"""

from flask import current_app

from app.extensions import db
from app.models import EmployeeDocument
from app.services.audit_service import audit
from app.services.document_storage import check_upload, discard_file, get_storage
from app.utils.dates import naive_utcnow
from .access import target_employee
from .categories import tenant_category
from .notifications import document_uploaded
from .upload_rules import check_may_upload, form_id, open_request, replaceable


def upload_document(principal, employee_ref, upload, form: dict) -> dict:
    employee = target_employee(principal, employee_ref)  # 404 outside the caller's reach first
    ids = {field: form_id(form, field) for field in ("categoryId", "requestId", "replaces")}
    category = tenant_category(principal.organisation_id, ids["categoryId"])
    request = open_request(principal, employee, ids["requestId"], category)
    is_manager = check_may_upload(principal, employee, category, request)
    previous = replaceable(principal, employee, ids["replaces"], is_manager)
    filename, content_type = check_upload(upload)
    title = (form.get("title") or "").strip()[:160] or filename

    storage = get_storage()
    # The size limit is enforced while streaming, so an oversized file never lands on disk.
    stored = storage.save(upload.stream, current_app.config["DOCUMENT_MAX_BYTES"])
    try:
        document = EmployeeDocument(
            organisation_id=principal.organisation_id, employee_id=employee.id,
            category_id=category.id, title=title, original_filename=filename,
            storage_key=stored.key, content_type=content_type, size_bytes=stored.size,
            sha256=stored.sha256, uploaded_by_id=principal.id,
            # Only HR may hide a document from its employee; employee uploads stay visible to them.
            visible_to_employee=not is_manager or form.get("visibleToEmployee") != "false",
            # HR's own uploads need no second review; employee uploads wait for HR.
            status="Approved" if is_manager else "Uploaded",
            reviewed_by_id=principal.id if is_manager else None,
            reviewed_at=naive_utcnow() if is_manager else None)
        db.session.add(document)
        db.session.flush()
        # The earlier version is kept as history, not deleted.
        if previous is not None:
            previous.status, previous.replaced_by_id = "Replaced", document.id
        if request is not None:
            request.status, request.document_id = "Submitted", document.id
        audit("document.uploaded", actor=principal.user, resource_type="employee_document",
              resource_id=document.id, organisation_id=principal.organisation_id,
              summary=f"{category.name} document uploaded for {employee.full_name}",
              meta={"replaces": previous.id if previous else None, "size": stored.size})
        if not is_manager:
            document_uploaded(document, employee, principal.user)
        db.session.commit()
    except BaseException:
        db.session.rollback()
        discard_file(storage, stored.key)  # never hides the error being raised
        raise
    return document.to_dict()
