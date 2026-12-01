"""A production configuration that passes every startup check, for tests to vary.

Built in memory: the real .env and database are never used, and create_app never
connects to the database.
"""

from app.config import ProductionConfig

SAFE = {
    "SECRET_KEY": "s" * 40,
    "JWT_SECRET_KEY": "j" * 40,
    "SQLALCHEMY_DATABASE_URI": "postgresql+psycopg2://watucore@db.example.internal:5432/prod"
                               "?sslmode=require",
    "CORS_ORIGINS": [],
    "FRONTEND_URL": "https://hr.example.com",
    "MAIL_SERVER": "smtp.example.com",
    "MAIL_DEFAULT_SENDER": "Watucore <noreply@example.com>",
    "REFRESH_COOKIE_SECURE": True,
    "PROXY_FIX_COUNT": 1,
    "DOCUMENT_STORAGE_PATH": "/srv/watucore/documents",
}


def _production(**overrides):
    return type("ProductionUnderTest", (ProductionConfig,), {**SAFE, **overrides})
