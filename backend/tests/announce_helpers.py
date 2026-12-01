"""Helpers for announcement lifecycle tests (uses leave_company's Ops/Finance tenant)."""

from app.extensions import db
from app.models import Announcement, Department
from tests.helpers import bearer

API = "/api/v1/announcements"


def post(client, token, **fields):
    body = {"title": "Notice", "body": "Please read this.", **fields}
    return client[0].post(API, headers=bearer(token), json=body)


def patch(client, token, announcement_id, **fields):
    return client[0].patch(f"{API}/{announcement_id}", headers=bearer(token), json=fields)


def publish(client, token, announcement_id):
    return client[0].post(f"{API}/{announcement_id}/publish", headers=bearer(token))


def titles(client, token) -> set[str]:
    return {row["title"] for row in client[0].get(API, headers=bearer(token)).get_json()}


def department_id(app, name="Ops") -> str:
    with app.app_context():
        return str(db.session.query(Department).filter_by(name=name).one().id)


def stored(app, announcement_id) -> Announcement:
    with app.app_context():
        row = db.session.get(Announcement, announcement_id)
        if row is not None:
            db.session.expunge(row)
        return row
