"""API route contract.

The frontend and any future API clients depend on these exact paths, methods
and endpoint names. Refactors (for example splitting a route module across
several files on one blueprint) must not change this list. When a route is
intentionally added, removed or renamed in an approved task, update
`fixtures/routes/*.txt` in the same change so the contract change is reviewable.
"""

from pathlib import Path

# One file per area; together they form the contract.
FIXTURE_DIR = Path(__file__).parent / "fixtures" / "routes"
IGNORED_METHODS = {"HEAD", "OPTIONS"}


def _current_routes(app) -> set[str]:
    routes = set()
    for rule in app.url_map.iter_rules():
        if rule.endpoint == "static":
            continue
        methods = ",".join(sorted(rule.methods - IGNORED_METHODS))
        routes.add(f"{methods} {rule.rule} {rule.endpoint}")
    return routes


def test_registered_routes_match_contract(app):
    expected = {line for path in sorted(FIXTURE_DIR.glob("*.txt"))
                for line in path.read_text().splitlines() if line.strip()}
    assert expected, f"no contract files found in {FIXTURE_DIR}"
    current = _current_routes(app)
    missing = sorted(expected - current)
    unexpected = sorted(current - expected)
    assert not missing and not unexpected, (
        f"Route contract changed.\nMissing: {missing}\nUnexpected: {unexpected}"
    )


def test_every_api_route_is_versioned(app):
    # All business endpoints live under /api/v1 so the API can evolve without
    # breaking deployed clients; /health is the single deliberate exception.
    for line in _current_routes(app):
        path = line.split(" ")[1]
        assert path.startswith("/api/v1/") or path == "/health", path
