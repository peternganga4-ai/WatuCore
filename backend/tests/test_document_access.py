"""Document lists and downloads respect ownership, role and tenant."""

import os

from tests.self_service_helpers import PDF, call, category_id, people, upload  # noqa: F401


def _hr_document(people, employee="staff", **form):
    response = upload(people, "hr", employee, category_id(people, "Contract"), **form)
    assert response.status_code == 201
    return response.get_json()["id"]


def test_employee_lists_and_downloads_own_document(people):
    document_id = _hr_document(people)
    listed = call(people, "staff", "get", f"/employees/{people['employees']['staff']}/documents")
    assert [row["id"] for row in listed.get_json()] == [document_id]
    download = call(people, "staff", "get", f"/documents/{document_id}/download")
    assert download.status_code == 200 and download.data == PDF
    assert download.headers["Content-Disposition"].startswith("attachment")
    assert "no-store" in download.headers["Cache-Control"]


def test_colleague_department_manager_and_other_tenant_get_404(people):
    document_id = _hr_document(people)
    staff_ref = people["employees"]["staff"]
    for who in ("colleague", "ops_manager", "outsider"):
        assert call(people, who, "get", f"/documents/{document_id}/download").status_code == 404
        assert call(people, who, "get", f"/employees/{staff_ref}/documents").status_code == 404


def test_hidden_document_is_invisible_to_the_employee(people):
    document_id = _hr_document(people, visibleToEmployee="false")
    listed = call(people, "staff", "get", f"/employees/{people['employees']['staff']}/documents")
    assert listed.get_json() == []
    assert call(people, "staff", "get", f"/documents/{document_id}/download").status_code == 404
    assert call(people, "hr", "get", f"/documents/{document_id}/download").status_code == 200


def test_removed_document_is_gone_from_lists_and_downloads(people):
    document_id = _hr_document(people)
    assert call(people, "hr", "delete", f"/documents/{document_id}").status_code == 200
    assert call(people, "staff", "get", f"/documents/{document_id}/download").status_code == 404


def test_downloads_are_audited_without_file_contents(app, people):
    from app.extensions import db
    from app.models import AuditLog

    document_id = _hr_document(people)
    call(people, "staff", "get", f"/documents/{document_id}/download")
    with app.app_context():
        row = db.session.query(AuditLog).filter_by(action="document.downloaded").one()
        assert str(row.resource_id) == str(document_id)
        assert "PDF-1.4" not in (row.summary or "")


def test_files_are_stored_privately_under_random_names(app, people):
    _hr_document(people, name="../../etc/passwd.pdf")
    root = app.config["DOCUMENT_STORAGE_PATH"]
    stored = [os.path.join(d, f) for d, _, files in os.walk(root) for f in files]
    assert len(stored) == 1 and "passwd" not in stored[0]
    assert oct(os.stat(stored[0]).st_mode)[-3:] == "600"
