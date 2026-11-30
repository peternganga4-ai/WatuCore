"""UTC timestamps and ISO-8601 formatting."""

from datetime import date, datetime, time, timezone


def utcnow() -> datetime:
    """Timezone-aware UTC. Store naive UTC in the DB, always return aware ISO."""
    return datetime.now(timezone.utc)


def naive_utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def iso(value) -> str | None:
    """Serialise a datetime the way the frontend expects (ISO 8601, UTC, Z-suffixed).

    SQLite hands back naive datetimes and PostgreSQL returns aware ones — both
    are normalised here so screens never have to guess.
    """
    if value is None:
        return None
    if isinstance(value, datetime):
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, time):
        return value.strftime("%H:%M")
    return str(value)


def date_iso(value) -> str | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.date().isoformat()
    return value.isoformat()
