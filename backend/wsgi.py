"""Production entry point: `gunicorn wsgi:app` (run from backend/).

Always builds the production configuration, so a deployment can never fall
back to development settings because an environment variable was missing.
Startup fails fast if secrets or DATABASE_URL are unsafe (see
app/core/production_checks.py).
"""

from app import create_app

app = create_app("production")
