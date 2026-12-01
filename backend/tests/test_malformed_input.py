"""Malformed client input is a clean 4xx, never a 500."""

import pytest
from flask_jwt_extended import create_access_token

from app.core.errors import ValidationError
from app.routes.query_params import parse_int
from tests.helpers import bearer


BAD_IDS = ["abc", "1.5", "", " ", "0x10", "-3", "0", "2147483648", "9" * 5000]


@pytest.mark.parametrize("raw", BAD_IDS)
def test_bad_ids_are_rejected(raw):
    with pytest.raises(ValidationError):
        parse_int("jobId", raw if raw.strip() else "x")


def test_ranges_and_flags():
    assert parse_int("jobId", "2147483647") == 2147483647
    assert parse_int("days", None, 7) == 7
    for name, raw in (("days", "100000"), ("months", "0"), ("year", "99999"), ("month", "13")):
        with pytest.raises(ValidationError):
            parse_int(name, raw)
    assert (parse_int("unread", "true"), parse_int("unread", "0")) == (1, 0)
    with pytest.raises(ValidationError):
        parse_int("unread", "maybe")


@pytest.mark.parametrize("path", [
    "/api/v1/applications?jobId=abc", "/api/v1/employees?departmentId=99999999999",
    "/api/v1/attendance/trend?days=100000", "/api/v1/leave/trend?year=99999",
    "/api/v1/attendance/overview?date=not-a-date", "/api/v1/performance/reviews?cycleId=-1",
])
def test_malformed_query_parameters_are_422(client, path):
    response = client[0].get(path, headers=bearer(client[1]))
    assert response.status_code == 422, (path, response.status_code)
    assert "Traceback" not in response.get_data(as_text=True)


@pytest.mark.parametrize("subject", ["abc", "99999999999999999999", "-1"])
def test_strange_token_subjects_are_401_not_500(app, client, subject):
    with app.app_context():
        token = create_access_token(identity=subject, additional_claims={"pwd": ""})
    assert client[0].get("/api/v1/auth/me", headers=bearer(token)).status_code == 401


@pytest.mark.parametrize("period", ["November 99999", "November 0", "0-11", "2026-13", "nonsense"])
def test_impossible_payroll_periods_are_422(client, period):
    response = client[0].post("/api/v1/payroll/runs", headers=bearer(client[1]),
                              json={"period": period})
    assert response.status_code == 422, (period, response.status_code)
