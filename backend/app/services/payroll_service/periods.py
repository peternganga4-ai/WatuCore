"""Payroll periods and run lookup."""

from datetime import date, timedelta

from app.core.errors import NotFoundError, ValidationError
from app.extensions import db
from app.models import PayrollRun
from app.utils.dates import add_months


MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]


PERIOD_HELP = "Use a period like 'November 2026' (years 2000-2100)."


def _checked_year(year: int) -> int:
    # Outside this range date() would crash (500) or the period would be nonsense.
    if not 2000 <= year <= 2100:
        raise ValidationError({"period": [PERIOD_HELP]})
    return year


def parse_period(period: str) -> tuple[date, date, date]:
    """Turn 'November 2026' (or '2026-11') into (start, end, default pay date)."""
    text = (period or "").strip()
    for idx, month_name in enumerate(MONTHS, start=1):
        named = text.lower().startswith(month_name.lower())
        if named or text[:3].lower() == month_name[:3].lower():
            try:
                year = _checked_year(int(text.replace(month_name, "").strip()))
            except ValueError as exc:
                raise ValidationError({"period": ["Use a period like 'November 2026'."]}) from exc
            start = date(year, idx, 1)
            end = add_months(start, 1) - timedelta(days=1)
            return start, end, date(year, idx, 28)
    try:
        year, month = text.split("-")[:2]
        start = date(_checked_year(int(year)), int(month), 1)
        end = add_months(start, 1) - timedelta(days=1)
        return start, end, date(start.year, start.month, 28)
    except (ValueError, IndexError) as exc:
        raise ValidationError({"period": ["Use a period like 'November 2026'."]}) from exc


def get_run(organisation_id: int, run_id: int) -> PayrollRun:
    run = db.session.query(PayrollRun).filter_by(
        id=run_id, organisation_id=organisation_id).one_or_none()
    if not run:
        raise NotFoundError("That payroll run could not be found.")
    return run


def find_run(organisation_id: int, period_or_id) -> PayrollRun:
    """Look a run up by numeric id or by period label ('November 2026')."""
    run = None
    if str(period_or_id).isdigit():
        run = db.session.query(PayrollRun).filter_by(
            id=int(period_or_id), organisation_id=organisation_id).one_or_none()
    if run is None:
        try:
            start, _, _ = parse_period(str(period_or_id))
        except ValidationError:
            raise NotFoundError("That payroll run could not be found.") from None
        run = db.session.query(PayrollRun).filter_by(
            organisation_id=organisation_id, period_start=start).one_or_none()
    if run is None:
        raise NotFoundError("That payroll run could not be found.")
    return run
