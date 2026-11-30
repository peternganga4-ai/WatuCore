"""Parsing dates and times from request input."""

from datetime import date, datetime, time, timezone


def parse_date(value, field="date") -> date | None:
    """Accepts 'YYYY-MM-DD' or full ISO timestamps. Raises ValueError on junk."""
    if value in (None, "", "—"):
        return None
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    if isinstance(value, datetime):
        return value.date()
    text = str(value).strip()
    try:
        return date.fromisoformat(text[:10])
    except ValueError as exc:
        raise ValueError(f"{field} must be a date in YYYY-MM-DD format.") from exc


def parse_time(value, field="time") -> time | None:
    """Accepts '07:52', '07:52:00' or a full ISO timestamp."""
    if value in (None, "", "—"):
        return None
    if isinstance(value, time):
        return value
    if isinstance(value, datetime):
        return value.time().replace(microsecond=0)
    text = str(value).strip()
    if "T" in text:
        text = datetime.fromisoformat(text.replace("Z", "+00:00")).astimezone(timezone.utc).time()
        return text.replace(microsecond=0)
    parts = text.split(":")
    try:
        hours = int(parts[0])
        minutes = int(parts[1]) if len(parts) > 1 else 0
        seconds = int(float(parts[2])) if len(parts) > 2 else 0
        return time(hours, minutes, seconds)
    except (ValueError, IndexError) as exc:
        raise ValueError(f"{field} must be a time in HH:MM format.") from exc
