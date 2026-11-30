"""Environment loading and typed environment-variable readers."""

import os
from pathlib import Path

from dotenv import load_dotenv

# backend/ (this file is backend/app/config/env.py). backend/.env is loaded before
# any config class body reads os.environ.
BASE_DIR = Path(__file__).resolve().parent.parent.parent
load_dotenv(BASE_DIR / ".env")


def _bool(name: str, default: bool = False) -> bool:
    return os.getenv(name, str(default)).strip().lower() in {"1", "true", "yes", "on"}


def _int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, default))
    except (TypeError, ValueError):
        return default


# Local-development fallback only; production refuses to start with it.
DEV_DATABASE_URL = "postgresql+psycopg2://watucore@localhost:5432/watucore_dev"
