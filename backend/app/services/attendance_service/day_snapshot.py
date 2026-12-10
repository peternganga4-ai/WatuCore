"""The audit view of one attendance day, recorded before and after each hand-made change.

Manual entries and correction approvals store these in the audit row's meta, so a day
can always be explained, and restored by hand, after it is overwritten.
"""

from app.utils.dates import hm

SNAPSHOT_FIELDS = ("checkIn", "checkOut", "status", "hours", "overtime", "lateMin",
                   "source", "note")
EMPTY_DAY = dict.fromkeys(SNAPSHOT_FIELDS)


def day_snapshot(record) -> dict | None:
    """The eight audited fields, or None for a day that has not been saved yet."""
    if record is None or record.id is None:
        return None
    return {"checkIn": hm(record.check_in), "checkOut": hm(record.check_out),
            "status": record.status, "hours": float(record.hours_worked or 0),
            "overtime": float(record.overtime_hours or 0), "lateMin": record.late_minutes,
            "source": record.source, "note": record.note}
