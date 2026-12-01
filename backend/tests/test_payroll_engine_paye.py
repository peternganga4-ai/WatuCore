"""Payroll engine: shilling rounding and progressive PAYE mechanics (synthetic tables)."""

import pytest

from app.core.errors import ValidationError
from app.services.payroll_engine import _money, compute_paye
from tests.payroll_tables import PAYE_RULES, scheme


@pytest.mark.parametrize("value, expected", [
    (2.4, 2), (2.5, 3), (2.6, 3), (0, 0), (-2.5, -3),
])
def test_money_rounds_half_up_to_whole_shillings(value, expected):
    # Half-up (not banker's rounding) so payslips match what payroll staff expect.
    assert _money(value) == expected


def test_paye_taxes_each_band_slice_at_its_own_rate():
    # 10,000 @10% + 20,000 @20% + 20,000 @30% = 1,000 + 4,000 + 6,000 = 11,000
    result = compute_paye(50000, scheme(PAYE_RULES))
    assert result["gross_tax"] == 11000
    assert result["personal_relief"] == 1000
    assert result["paye"] == 10000
    assert [band["taxable"] for band in result["bands"]] == [10000, 20000, 20000]


def test_paye_relief_never_produces_negative_tax():
    # 5,000 @10% = 500 gross tax, less 1,000 relief, floors at zero.
    result = compute_paye(5000, scheme(PAYE_RULES))
    assert result["gross_tax"] == 500
    assert result["paye"] == 0


def test_paye_on_zero_taxable_pay_has_no_bands():
    result = compute_paye(0, scheme(PAYE_RULES))
    assert result["paye"] == 0
    assert result["bands"] == []


def test_insurance_relief_is_a_rate_of_its_base_and_respects_the_cap():
    rules = {**PAYE_RULES, "insurance_relief_rate": 0.15, "insurance_relief_cap": 500}
    under_cap = compute_paye(50000, scheme(rules), insurance_relief_base=2000)
    assert under_cap["insurance_relief"] == 300
    assert under_cap["paye"] == 11000 - 1000 - 300
    capped = compute_paye(50000, scheme(rules), insurance_relief_base=10000)
    assert capped["insurance_relief"] == 500


def test_paye_scheme_without_bands_is_rejected():
    # Better to stop the run than to silently pay people with zero tax deducted.
    with pytest.raises(ValidationError):
        compute_paye(50000, scheme({"personal_relief": 1000}))
