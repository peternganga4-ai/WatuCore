"""Serving a stored document to an authorised caller."""

from flask import send_file

from app.extensions import db
from app.services.audit_service import audit
from app.services.document_storage import get_storage
from .access import get_document


def document_download(principal, document_id: int):
    """Authorise, audit, then stream the file as an attachment (never inline).

    Every download is audited (who, which document) because these files hold
    identity and contract data; file contents never reach the logs.
    """
    document = get_document(principal, document_id)
    path = get_storage().open_path(document.storage_key)
    audit("document.downloaded", actor=principal.user, resource_type="employee_document",
          resource_id=document.id, summary=f"Document #{document.id} downloaded",
          organisation_id=principal.organisation_id)
    db.session.commit()
    response = send_file(path, mimetype=document.content_type, as_attachment=True,
                         download_name=document.original_filename, max_age=0,
                         conditional=False, etag=False)
    response.headers["Cache-Control"] = "private, no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response
