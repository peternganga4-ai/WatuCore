"""Row locks for leave decisions and balance changes.

Every write path takes PostgreSQL row locks (SELECT ... FOR UPDATE) before it
checks and changes state, so concurrent requests are serialised:
- decide / cancel lock the leave request, then its balance row. A second,
  concurrent decision waits, then re-reads the committed status and is refused.
- apply locks the employee row, then the balance row, so two applications by
  the same person cannot both pass the overlap and balance checks.
Lock order is always employee/request before balance, which avoids deadlocks.
Locks are released when the request's transaction commits or rolls back.

SQLite (used by the test suite) ignores FOR UPDATE; tests check the generated
PostgreSQL SQL, and real concurrency still needs a PostgreSQL test run.
"""

from app.extensions import db
from app.models import Employee, LeaveBalance, LeaveRequest


def request_query(organisation_id: int, request_id: int):
    return db.session.query(LeaveRequest).filter(
        LeaveRequest.id == request_id, LeaveRequest.organisation_id == organisation_id,
    ).with_for_update(of=LeaveRequest)


def balance_query(employee_id: int, leave_type_id: int, year: int):
    return db.session.query(LeaveBalance).filter_by(
        employee_id=employee_id, leave_type_id=leave_type_id, leave_year=year,
    ).with_for_update(of=LeaveBalance)


def employee_query(organisation_id: int, employee_id: int):
    return db.session.query(Employee).filter(
        Employee.id == employee_id, Employee.organisation_id == organisation_id,
    ).with_for_update(of=Employee)


def lock_employee(organisation_id: int, employee_id: int) -> None:
    """Serialise one employee's leave applications until this transaction ends."""
    employee_query(organisation_id, employee_id).one()
