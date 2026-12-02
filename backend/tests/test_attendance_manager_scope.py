"""Department managers see only their department in attendance views; a manager without a
department sees only themselves; payroll totals need payroll permission."""

from datetime import date, timedelta

from app.extensions import db
from app.models import AttendanceRecord, Department, PayrollRun
from tests.helpers import add_employee, add_user, bearer, tenant, token_for


def _workday():
    day = date.today()
    while day.isoweekday() > 5:
        day -= timedelta(days=1)
    return day


def _seed():
    org = tenant()
    finance, ops = (Department(organisation_id=org.id, name=n) for n in ("Finance", "Ops"))
    db.session.add_all([finance, ops])
    db.session.flush()
    day = _workday()
    for number, dept in (("FIN-1", finance.id), ("FIN-2", finance.id), ("LOOSE-1", None)):
        emp = add_employee(org, number, department_id=dept)
        db.session.add(AttendanceRecord(organisation_id=org.id, employee_id=emp.id,
                                        work_date=day, status="Present"))
    db.session.add(PayrollRun(organisation_id=org.id, period="November 2026",
                              period_start=date(2026, 11, 1), period_end=date(2026, 11, 30),
                              net_total=4_321_000))
    users = {"nodept": add_user(org, "nodept@example.test", "dept_manager", add_employee(org, "MGR-0")),
             "ops": add_user(org, "ops@example.test", "dept_manager",
                             add_employee(org, "MGR-1", department_id=ops.id))}
    db.session.commit()
    return day.isoformat(), {k: token_for(u) for k, u in users.items()}


def _numbers(resp):
    return {row["employeeId"] for row in resp.json["records"]}


def test_manager_without_department_sees_only_themselves(client):
    c, _, _ = client
    with c.application.app_context():
        day, tok = _seed()
    h = bearer(tok["nodept"])
    overview = c.get(f"/api/v1/attendance/overview?date={day}", headers=h)
    assert overview.status_code == 200
    assert _numbers(overview) == {"MGR-0"}
    assert overview.json["summary"]["expected"] == 1
    assert overview.json["summary"]["payroll"] is None
    assert all(point["present"] == 0 for point in overview.json["trend"])
    trend = c.get("/api/v1/attendance/trend?days=7", headers=h).json
    assert {point["headcount"] for point in trend} == {1}
    assert all(point["present"] == 0 for point in trend)


def test_department_manager_gets_no_payroll_total(client):
    c, _, _ = client
    with c.application.app_context():
        day, tok = _seed()
    overview = c.get(f"/api/v1/attendance/overview?date={day}", headers=bearer(tok["ops"]))
    assert _numbers(overview) == {"MGR-1"}
    assert overview.json["summary"]["payroll"] is None
    assert overview.json["summary"]["payrollPeriod"] is None


def test_admin_keeps_company_view_and_payroll_total(client):
    c, admin, _ = client
    with c.application.app_context():
        day, _ = _seed()
    overview = c.get(f"/api/v1/attendance/overview?date={day}", headers=bearer(admin))
    assert {"FIN-1", "FIN-2", "LOOSE-1", "MGR-0", "MGR-1"} <= _numbers(overview)
    assert overview.json["summary"]["payroll"] == 4_321_000
    assert max(p["present"] for p in overview.json["trend"]) == 3
