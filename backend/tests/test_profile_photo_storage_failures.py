"""A failed photo-file deletion never undoes or misreports a committed photo change."""

import pytest

from app.extensions import db
from app.models import Employee
from app.services.document_storage import LocalDocumentStorage
from app.services.employee_service import photo
from tests.self_service_helpers import PNG, call, people  # noqa: F401
from tests.test_profile_photo_and_email import _photo


def _broken_delete(_storage, _key):
    raise PermissionError("storage refused the delete")


def _key(app, people):
    with app.app_context():
        return db.session.get(Employee, people["employees"]["staff"]).photo_storage_key


def _stored(app):
    return LocalDocumentStorage(app.config["DOCUMENT_STORAGE_PATH"]).stored_keys()


def test_replacement_succeeds_even_if_the_old_photo_cannot_be_deleted(app, people,
                                                                       monkeypatch):
    _photo(people, "staff", "staff")
    old = _key(app, people)
    monkeypatch.setattr(LocalDocumentStorage, "delete", _broken_delete)
    response = _photo(people, "staff", "staff")
    assert response.status_code == 200 and response.get_json() == {"hasPhoto": True}
    new = _key(app, people)
    assert new and new != old and _stored(app) == {old, new}  # old file left as an orphan
    image = call(people, "hr", "get", f"/employees/{people['employees']['staff']}/photo")
    assert image.status_code == 200 and image.data == PNG


def test_removal_succeeds_even_if_the_file_cannot_be_deleted(app, people, monkeypatch):
    _photo(people, "staff", "staff")
    monkeypatch.setattr(LocalDocumentStorage, "delete", _broken_delete)
    path = f"/employees/{people['employees']['staff']}/photo"
    response = call(people, "staff", "delete", path)
    assert response.status_code == 200 and response.get_json() == {"hasPhoto": False}
    assert _key(app, people) is None
    assert call(people, "hr", "get", path).status_code == 404


def test_failed_photo_change_keeps_the_old_photo_and_raises_the_original_error(app, people,
                                                                               monkeypatch):
    _photo(people, "staff", "staff")
    old = _key(app, people)

    def fail(*_args, **_kwargs):
        raise RuntimeError("database write failed")

    monkeypatch.setattr(photo, "audit", fail)
    monkeypatch.setattr(LocalDocumentStorage, "delete", _broken_delete)
    with pytest.raises(RuntimeError, match="database write failed"):
        _photo(people, "staff", "staff")
    assert _key(app, people) == old and old in _stored(app)


def test_failed_photo_change_removes_the_new_file(app, people, monkeypatch):
    _photo(people, "staff", "staff")
    old = _key(app, people)
    monkeypatch.setattr(photo, "audit", lambda *a, **k: (_ for _ in ()).throw(RuntimeError()))
    with pytest.raises(RuntimeError):
        _photo(people, "staff", "staff")
    assert _key(app, people) == old and _stored(app) == {old}
