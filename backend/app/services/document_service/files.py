"""Serving a stored document to an authorised caller."""

from app.core.errors import NotFoundError
from app.extensions import db
from app.services.audit_service import audit
from app.services.document_storage import get_storage, private_file_response
from .access import get_document

FILE_MISSING = ("This document's file is missing from storage. "
                "Ask HR to upload it again.")


def document_download(principal, document_id: int):
    """Authorise, audit, then stream the file as an attachment (never inline).

    Every download is audited (who, which document) because these files hold
    identity and contract data; file contents never reach the logs.
    """
    document = get_document(principal, document_id)  # tenant and ownership rules first
    storage = get_storage()
    if not storage.exists(document.storage_key):
        # Recorded (and committed, since the error response does not commit) so HR can see
        # the failure; the reply names no path, key or filename.
        audit("document.download_failed", actor=principal.user, status="failure",
              resource_type="employee_document", resource_id=document.id,
              summary=f"Document #{document.id} download failed: file missing from storage",
              organisation_id=principal.organisation_id)
        db.session.commit()
        raise NotFoundError(FILE_MISSING)
    handle = storage.open(document.storage_key)  # opened before the audit claims success
    try:
        audit("document.downloaded", actor=principal.user, resource_type="employee_document",
              resource_id=document.id, summary=f"Document #{document.id} downloaded",
              organisation_id=principal.organisation_id)
        db.session.commit()
    except BaseException:
        handle.close()
        raise
    # Server-determined type and sanitised name; always an attachment, never inline.
    return private_file_response(handle, document.content_type, document.original_filename)
