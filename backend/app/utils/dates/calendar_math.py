"""Clock and calendar arithmetic: minutes, months and working days."""

from datetime import date, datetime, time


def hm(value: time | None) -> str | None:
    """Formats a time as 'HH:MM' — the shape every attendance screen renders."""
    return value.strftime("%H:%M") if value else None


# Despite the name, returns hours (two decimals); attendance stores it as hours_worked.
def minutes_between(start: time | None, end: time | None) -> float | None:
    if start is None or end is None:
        return None
    start_min = start.hour * 60 + start.minute
    end_min = end.hour * 60 + end.minute
    diff = end_min - start_min
    if diff < 0:  # overnight shift
        diff += 24 * 60
    return round(diff / 60, 2)


def month_key(value: date | datetime) -> str:
    return f"{value.year:04d}-{value.month:02d}"


def month_label(year: int, month: int) -> str:
    return date(year, month, 1).strftime("%B %Y")


def add_months(value: date, months: int) -> date:
    month = value.month - 1 + months
    year = value.year + month // 12
    month = month % 12 + 1
    import calendar

    day = min(value.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)


def working_days(start: date, end: date) -> int:
    """Inclusive calendar-day count. Kenyan leave policy counts calendar days."""
    if end < start:
        return 0
    return (end - start).days + 1
