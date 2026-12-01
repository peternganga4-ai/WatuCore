"""Progressive PAYE from the scheme's bands and reliefs."""

from app.core.errors import ValidationError
from app.models import StatutoryScheme
from .schemes import _money


def compute_paye(taxable_pay: int, scheme: StatutoryScheme, personal_relief: int = 0,
                 insurance_relief_rate: float = 0.0, insurance_relief_base: int = 0) -> dict:
    """Progressive PAYE from the scheme's band table.

    rules["bands"] = [{"up_to": 24000, "rate": 0.10}, ..., {"up_to": null, "rate": 0.35}]
    """
    bands = (scheme.rules or {}).get("bands") or []
    if not bands:
        raise ValidationError(message=f"PAYE scheme {scheme.version} has no bands configured.")

    # Marginal rates: each band taxes only the slice of pay that falls inside it.
    remaining = max(0, taxable_pay)
    lower = 0
    gross_tax = 0.0
    breakdown = []
    for band in bands:
        up_to = band.get("up_to")
        rate = float(band.get("rate", 0))
        if up_to is None:
            slice_amount = remaining
        else:
            slice_amount = min(remaining, max(0, float(up_to) - lower))
        # Nothing falls in this band; move the lower bound on without adding tax.
        if slice_amount <= 0:
            lower = float(up_to) if up_to is not None else lower
            continue
        tax = slice_amount * rate
        gross_tax += tax
        breakdown.append({"from": _money(lower), "to": _money(up_to) if up_to is not None else None,
                          "rate": rate, "taxable": _money(slice_amount), "tax": _money(tax)})
        remaining -= slice_amount
        lower = float(up_to) if up_to is not None else lower
        if remaining <= 0:
            break

    rules = scheme.rules or {}
    # Reliefs come from the scheme version in force, so a statutory change is data, not code.
    relief = int(rules.get("personal_relief", personal_relief) or 0)
    ins_rate = float(rules.get("insurance_relief_rate", insurance_relief_rate) or 0)
    ins_cap = rules.get("insurance_relief_cap")
    insurance_relief = _money(insurance_relief_base * ins_rate) if ins_rate else 0
    if ins_cap is not None:
        insurance_relief = min(insurance_relief, int(ins_cap))

    # Reliefs reduce tax but are not refundable, hence the floor at zero below.
    paye = _money(gross_tax) - relief - insurance_relief
    return {
        "gross_tax": _money(gross_tax),
        "personal_relief": relief,
        "insurance_relief": insurance_relief,
        "paye": max(0, paye),
        "bands": breakdown,
    }
