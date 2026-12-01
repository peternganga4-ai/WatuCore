"""Payroll engine: tiered and flat-rate contribution mechanics (synthetic tables)."""

from app.services.payroll_engine import _simple_contribution, compute_tiered
from tests.payroll_tables import TIERED_RULES, scheme


def test_tiered_contribution_slices_pay_and_caps_at_max_base():
    # Base capped at 20,000. Tier 1: 5,000 → 300 / 300. Tier 2: 15,000 → 900 / 450.
    result = compute_tiered(50000, scheme(TIERED_RULES))
    assert result["base"] == 20000
    assert result["employee"] == 1200
    assert result["employer"] == 750
    assert [tier["base"] for tier in result["tiers"]] == [5000, 15000]


def test_tiered_contribution_below_first_tier_uses_only_that_tier():
    result = compute_tiered(3000, scheme(TIERED_RULES))
    assert result["employee"] == 180
    assert result["employer"] == 180
    assert len(result["tiers"]) == 1


def test_scheme_without_tiers_falls_back_to_flat_rate():
    flat = scheme({"max_base": 100000}, employee_rate=0.02)
    assert compute_tiered(50000, flat)["employee"] == 1000


def test_flat_rate_contribution_is_capped_by_max_base():
    result = _simple_contribution(150000, scheme({"max_base": 100000}, employee_rate=0.02))
    assert result["base"] == 100000
    assert result["employee"] == 2000
    assert result["employer"] == 0


def test_flat_rate_minimum_contribution_applies_to_low_earners():
    rules = {"minimum_contribution": 300}
    result = _simple_contribution(5000, scheme(rules, employee_rate=0.02))
    # 2% of 5,000 is 100, raised to the configured minimum.
    assert result["employee"] == 300


def test_flat_rate_reads_rates_from_rules_when_scheme_columns_are_empty():
    rules = {"employee_rate": 0.01, "employer_rate": 0.01}
    result = _simple_contribution(40000, scheme(rules))
    assert result["employee"] == 400
    assert result["employer"] == 400
