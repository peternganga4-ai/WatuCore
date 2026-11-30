"""Default settings for a new organisation."""

def default_settings() -> dict:
    """Organisation settings the frontend reads from /organisations/current."""
    return {
        "currency": "KES",
        "date_format": "DD/MM/YYYY",
        "timezone": "Africa/Nairobi (EAT, UTC+3)",
        "timezone_name": "Africa/Nairobi",
        "work_day_start": "08:00",
        "work_day_end": "17:00",
        "late_grace_minutes": 15,
        "work_days": [1, 2, 3, 4, 5],
        "pay_cycle": "monthly",
        "leave_year_start_month": 1,
        "primary_color": "#5B2BEF",
        "password_min_length": 8,
        "require_2fa": False,
        "session_timeout_minutes": 60,
        "notifications": {
            "email": {"leave": True, "payroll": True, "performance": True,
                      "announcements": True, "system": False},
            "sms": {"leave": True, "payroll": False, "performance": False,
                    "announcements": False, "system": False},
            "inApp": {"leave": True, "payroll": True, "performance": True,
                      "announcements": True, "system": True},
        },
        "integrations": {},
        "branding": {},
    }
