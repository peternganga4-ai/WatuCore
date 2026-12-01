"""Personal email self-service and private profile photos."""

import io

from tests.self_service_helpers import PDF, PNG, call, people  # noqa: F401


def _photo(people, who, owner, content=PNG, name="me.png"):
    return call(people, who, "put", f"/employees/{people['employees'][owner]}/photo",
                data={"file": (io.BytesIO(content), name)}, content_type="multipart/form-data")


def test_employee_sets_personal_email_but_not_work_email(people):
    staff = people["employees"]["staff"]
    ok = call(people, "staff", "patch", f"/employees/{staff}",
              json={"personalEmail": "me@mail.test"})
    assert ok.status_code == 200 and ok.get_json()["personalEmail"] == "me@mail.test"
    assert call(people, "staff", "patch", f"/employees/{staff}",
                json={"personalEmail": "not-an-email"}).status_code == 422
    assert call(people, "staff", "patch", f"/employees/{staff}",
                json={"email": "new@work.test"}).status_code == 403


def test_department_manager_does_not_see_personal_email(people):
    staff = people["employees"]["staff"]
    call(people, "staff", "patch", f"/employees/{staff}", json={"personalEmail": "me@mail.test"})
    record = call(people, "ops_manager", "get", f"/employees/{staff}").get_json()
    assert "personalEmail" not in record


def test_employee_uploads_own_photo_and_colleagues_cannot_change_it(people):
    assert _photo(people, "staff", "staff").get_json() == {"hasPhoto": True}
    assert _photo(people, "colleague", "staff").status_code == 404
    assert _photo(people, "ops_manager", "staff").status_code == 403
    image = call(people, "hr", "get", f"/employees/{people['employees']['staff']}/photo")
    assert image.status_code == 200 and image.data == PNG
    assert image.mimetype == "image/png" and "no-store" in image.headers["Cache-Control"]


def test_only_real_images_are_accepted_as_photos(people):
    assert _photo(people, "staff", "staff", content=PDF, name="me.pdf").status_code == 422
    assert _photo(people, "staff", "staff", content=PDF, name="me.png").status_code == 422


def test_other_tenants_cannot_load_the_photo(people):
    _photo(people, "staff", "staff")
    path = f"/employees/{people['employees']['staff']}/photo"
    assert call(people, "outsider", "get", path).status_code == 404
    assert call(people, "staff", "delete", path).get_json() == {"hasPhoto": False}
    assert call(people, "staff", "get", path).status_code == 404
