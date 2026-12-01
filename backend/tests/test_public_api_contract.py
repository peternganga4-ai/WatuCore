"""Internal import contract for services, schemas and models.

Routes call services as `leave_service.decide(...)` and some modules import
functions directly (`from app.services.employee_service import resolve_employee`).
When a large module is split into a package, its `__init__.py` must keep
re-exporting every name listed in `fixtures/public_api/*.txt`, otherwise imports
break at runtime. Update the fixture only when a name is deliberately removed.
"""

import importlib
from pathlib import Path

# One file per area; together they form the contract.
FIXTURE_DIR = Path(__file__).parent / "fixtures" / "public_api"


def _contract() -> list[tuple[str, str]]:
    entries = []
    lines = [line for path in sorted(FIXTURE_DIR.glob("*.txt"))
             for line in path.read_text().splitlines()]
    assert lines, f"no contract files found in {FIXTURE_DIR}"
    for line in lines:
        if line.strip():
            module, name = line.strip().split(":")
            entries.append((module, name))
    return entries


def test_every_public_name_is_still_importable():
    missing = []
    for module_path, name in _contract():
        module = importlib.import_module(module_path)
        if not hasattr(module, name):
            missing.append(f"{module_path}:{name}")
    assert not missing, f"Public names no longer importable: {missing}"


def test_contract_covers_core_security_entry_points():
    # Guard the guard: if these disappear from the fixture, the contract test
    # would silently stop protecting authentication and tenant scoping.
    names = {f"{module}:{name}" for module, name in _contract()}
    for required in (
        "app.services.auth_service:current_principal",
        "app.services.auth_service:login",
        "app.services.auth_service:refresh",
        "app.services.employee_service:resolve_employee",
        "app.services.employee_service:scope_query",
        "app.services.payroll_engine:compute_employee_payslip",
    ):
        assert required in names
