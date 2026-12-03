"""One tenant with HR, two employees in two departments, a manager per
department, plus an employee in a second tenant. Throwaway database and a
temporary document folder only.
"""

import io

import pytest

from app.extensions import db
from app.models import Department, Notification
from app.services.document_service.categories import seed_default_categories
from tests.helpers import add_employee, add_user, bearer, tenant, token_for

PDF = b"%PDF-1.4 test document\n"
PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32


@pytest.fixture()
def people(app, client, tmp_path):
    """{"tokens": {name: token}, "users": {name: id}, "employees": {name: id}}."""
    app.config["DOCUMENT_STORAGE_PATH"] = str(tmp_path / "documents")
    with app.app_context():
        org, other = tenant(), tenant("tenant-b")
        ops, sales = Department(organisation_id=org.id, name="Ops"), \
            Department(organisation_id=org.id, name="Sales")
        db.session.add_all([ops, sales])
        # Real organisations get their categories when created (seed_org_defaults).
        seed_default_categories(org.id)
        seed_default_categories(other.id)
        cast = {"hr": ("hr_manager", org, ops), "staff": ("employee", org, ops),
                "colleague": ("employee", org, sales), "ops_manager": ("dept_manager", org, ops),
                "sales_manager": ("dept_manager", org, sales),
                "outsider": ("hr_manager", other, None)}
        result = {"tokens": {}, "users": {}, "employees": {}}
        for name, (role, company, department) in cast.items():
            employee = add_employee(company, name.upper().replace("_", "-"),
                                    department_id=department.id if department else None)
            user = add_user(company, f"{name}@self.test", role, employee=employee)
            db.session.flush()
            result["tokens"][name] = token_for(user)
            result["users"][name], result["employees"][name] = user.id, employee.id
        db.session.commit()
    result["client"] = client[0]
    return result


def call(people, who, method, path, **kwargs):
    return getattr(people["client"], method)(f"/api/v1{path}",
                                             headers=bearer(people["tokens"][who]), **kwargs)


def upload(people, who, employee, category_id, content=PDF, name="file.pdf", **form):
    data = {"file": (io.BytesIO(content), name), "categoryId": str(category_id), **form}
    return call(people, who, "post", f"/employees/{people['employees'][employee]}/documents",
                data=data, content_type="multipart/form-data")


def category_id(people, name):
    rows = call(people, "hr", "get", "/document-categories").get_json()
    return next(row["id"] for row in rows if row["name"] == name)


def notified(app, people, who) -> list[str]:
    with app.app_context():
        return [n.title for n in db.session.query(Notification).filter_by(
            user_id=people["users"][who])]
