"""Application configuration. Import from here; submodules are an implementation detail."""

from app.config.base import BaseConfig  # noqa: F401
from app.config.env import BASE_DIR, DEV_DATABASE_URL, _bool, _int  # noqa: F401
from app.config.environments import (  # noqa: F401
    CONFIG_MAP, DevelopmentConfig, ProductionConfig, TestingConfig, resolve_config)
