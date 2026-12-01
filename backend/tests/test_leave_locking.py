"""Leave writes take PostgreSQL row locks.

SQLite ignores FOR UPDATE, so these tests check (1) the SQL generated for
PostgreSQL and (2) that every write path goes through the locking queries.
Real concurrent behaviour must still be verified against PostgreSQL.
"""

from sqlalchemy.dialects import postgresql

from app.services import leave_approval, leave_locks
from app.services.leave_service import applications, balances
from tests.helpers import bearer
from tests.leave_helpers import apply, decide, leave_company, weekday


def _pg_sql(query) -> str:
    return str(query.statement.compile(dialect=postgresql.dialect()))


def test_lock_queries_compile_to_select_for_update_on_postgresql(app):
    with app.app_context():
        assert "FOR UPDATE OF leave_requests" in _pg_sql(leave_locks.request_query(1, 2))
        assert "FOR UPDATE OF leave_balances" in _pg_sql(leave_locks.balance_query(1, 2, 2026))
        assert "FOR UPDATE OF employees" in _pg_sql(leave_locks.employee_query(1, 2))
        assert "organisation_id" in _pg_sql(leave_locks.request_query(1, 2))  # still tenant-scoped


def _spy(monkeypatch, module, name, calls):
    original = getattr(module, name)
    def wrapper(*args, **kwargs):
        calls.append(name)
        return original(*args, **kwargs)
    monkeypatch.setattr(module, name, wrapper)


def test_apply_decide_and_cancel_all_take_their_locks(app, client, monkeypatch):
    tokens = leave_company(app)
    calls = []
    _spy(monkeypatch, applications, "lock_employee", calls)
    _spy(monkeypatch, balances, "balance_query", calls)
    _spy(monkeypatch, leave_approval, "request_query", calls)
    first = apply(client[0], tokens["employee"], weekday(10), weekday(10)).get_json()["id"]
    assert calls[:2] == ["lock_employee", "balance_query"]  # employee before balance
    calls.clear()
    assert decide(client[0], tokens["hr_manager"], first).status_code == 200
    assert calls == ["request_query", "balance_query"]  # request before balance
    second = apply(client[0], tokens["employee"], weekday(12), weekday(12)).get_json()["id"]
    calls.clear()
    cancelled = client[0].delete(f"/api/v1/leave-requests/{second}",
                                 headers=bearer(tokens["employee"]))
    assert cancelled.status_code == 200 and calls == ["request_query", "balance_query"]
