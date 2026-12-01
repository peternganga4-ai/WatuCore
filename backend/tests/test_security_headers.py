"""Baseline security headers and no-store caching of sensitive replies."""

from tests.helpers import bearer

BASELINE = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
}


def _assert_baseline(response):
    for name, value in BASELINE.items():
        assert response.headers.get(name) == value, name


def test_public_endpoints_get_the_baseline_headers(client):
    response = client[0].get("/health")
    _assert_baseline(response)


def test_authenticated_responses_are_never_cached(client):
    test_client, access, _ = client
    response = test_client.get("/api/v1/employees", headers=bearer(access))
    assert response.status_code == 200
    _assert_baseline(response)
    assert response.headers["Cache-Control"] == "no-store"
    assert response.headers["Pragma"] == "no-cache"


def test_auth_endpoints_are_never_cached_even_without_a_session(client):
    response = client[0].post("/api/v1/auth/login", json={"email": "x@example.test",
                                                          "password": "Wrong#Guess123"})
    assert response.headers["Cache-Control"] == "no-store"
    _assert_baseline(response)


def test_error_responses_also_carry_the_headers(client):
    response = client[0].get("/api/v1/employees")  # no token: 401
    assert response.status_code == 401
    _assert_baseline(response)
