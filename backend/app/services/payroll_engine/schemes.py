"""Whole-shilling rounding and resolving the statutory scheme in force on a pay date."""

from datetime import date

from app.extensions import db
from app.models import StatutoryScheme


def _money(value: float) -> int:
    """Round to whole shillings, half-up (avoids banker's rounding surprises)."""
    return int(value + 0.5) if value >= 0 else -int(-value + 0.5)


def resolve_scheme(code: str, on_date: date, organisation_id: int) -> StatutoryScheme | None:
    """The scheme version that was in force on `on_date` for this tenant.

    Prefers a tenant-specific scheme and falls back to the platform-wide one.
    """
    base = db.session.query(StatutoryScheme).filter(
        StatutoryScheme.code == code,
        StatutoryScheme.is_active.is_(True),
        StatutoryScheme.effective_from <= on_date,
        db.or_(StatutoryScheme.organisation_id == organisation_id,
               StatutoryScheme.organisation_id.is_(None)),
    )
    rows = base.all()
    if not rows:
        return None

    def still_valid(row):
        return row.effective_to is None or row.effective_to >= on_date

    rows = [r for r in rows if still_valid(r)]
    if not rows:
        return None
    # Tenant-specific beats platform default; within that, latest effective_from.
    rows.sort(key=lambda r: (r.organisation_id is not None, r.effective_from), reverse=True)
    return rows[0]


def is_illustrative_scheme(scheme) -> bool:
    """Demo or unverified statutory table: never acceptable for approved payroll.

    A scheme counts as verified only when it belongs to the tenant AND its rules
    do not carry the `illustrative` marker. The tables seeded at sign-up are
    tenant-owned but marked illustrative ("DEMO DATA ONLY"), so they stay
    illustrative until a payroll configurator replaces them with checked figures.
    A missing scheme is treated as illustrative (fail closed).
    """
    if scheme is None or scheme.organisation_id is None:
        return True
    return bool((scheme.rules or {}).get("illustrative"))
