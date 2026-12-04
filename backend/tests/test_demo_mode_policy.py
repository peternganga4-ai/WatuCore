"""Demo Mode policy: every write route is either explicitly allowed or blocked."""

from app.core.demo_mode import ALLOWED_WRITES, SAFE_METHODS

# Whole blueprints a public visitor must never write to.
BLOCKED_BLUEPRINTS = ("admin.", "user_links.", "settings.", "platform.", "documents.",
                      "recruitment.")
# Individually named sensitive writes from the approved audit.
MUST_BLOCK = {
    ("POST", "auth.register_company"), ("POST", "auth.verify_email"),
    ("POST", "auth.activate_invitation"), ("POST", "auth.change_password"),
    ("PATCH", "auth.update_me"), ("POST", "employees.create_employee"),
    ("PATCH", "employees.update_employee"), ("DELETE", "employees.delete_employee"),
    ("POST", "employees.deactivate_employee"), ("PUT", "employees.set_photo"),
    ("DELETE", "employees.remove_photo"), ("POST", "employees.create_department"),
    ("PATCH", "employees.update_department"), ("POST", "employees.request_change"),
    ("POST", "employees.cancel_change"), ("POST", "employees.decide_change"),
    ("POST", "leave.create_type"), ("PATCH", "leave.update_type"),
    ("POST", "payroll.create_scheme"), ("POST", "comms.create_announcement"),
    ("PATCH", "comms.update_announcement"), ("POST", "comms.publish_announcement"),
    ("DELETE", "comms.delete_announcement"), ("PATCH", "comms.announcement_moderate"),
    ("POST", "comms.announcement_add_comment"), ("POST", "performance.create_cycle"),
    ("POST", "performance.launch_cycle"), ("DELETE", "performance.delete_goal"),
}


def _write_pairs(app) -> set[tuple[str, str]]:
    # rule.methods includes Flask's automatic HEAD (with GET) and OPTIONS: not writes.
    return {(method, rule.endpoint) for rule in app.url_map.iter_rules()
            for method in rule.methods - SAFE_METHODS}


def test_every_allowed_pair_is_a_real_write_route(app):
    missing = sorted(ALLOWED_WRITES - _write_pairs(app))
    assert not missing, f"Allowlisted pairs not in the URL map: {missing}"
    assert all(method not in SAFE_METHODS for method, _ in ALLOWED_WRITES)


def test_all_82_write_routes_are_accounted_for(app):
    writes = _write_pairs(app)
    assert len(writes) == 82
    assert len(ALLOWED_WRITES) == 29
    assert len(writes - ALLOWED_WRITES) == 53


def test_recruitment_and_sensitive_admin_routes_stay_blocked(app):
    allowed = {endpoint for _, endpoint in ALLOWED_WRITES}
    assert not [e for e in allowed if e.startswith(BLOCKED_BLUEPRINTS)]
    assert not MUST_BLOCK & ALLOWED_WRITES
    assert MUST_BLOCK <= _write_pairs(app), "a must-block route was renamed: update the list"
    blueprint_writes = {pair for pair in _write_pairs(app) if pair[1].startswith(BLOCKED_BLUEPRINTS)}
    assert len(blueprint_writes) == 25  # admin 4, user_links 1, settings 4, platform 2, documents 7, recruitment 7


def test_no_route_can_slip_a_write_through_a_safe_method(app):
    for rule in app.url_map.iter_rules():
        writes = rule.methods - SAFE_METHODS
        # One write method per rule, never mixed with GET, so a GET can never run a write view.
        assert len(writes) <= 1 and not (writes and "GET" in rule.methods), rule.rule
        # OPTIONS is answered by Flask itself, never by a view; HEAD only exists with GET.
        assert rule.provide_automatic_options is not False, rule.rule
        assert "HEAD" not in rule.methods or "GET" in rule.methods, rule.rule
