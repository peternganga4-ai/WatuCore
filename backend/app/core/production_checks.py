"""Refuse to start a non-development server with unsafe settings (fail closed)."""

from app.core.deployment_checks import deployment_problems, deployment_warnings

PLACEHOLDER_PREFIXES = ("dev-only-", "change-me")
MIN_SECRET_LENGTH = 32


def production_problems(config, dev_database_url: str) -> list[str]:
    """Return every unsafe setting; an empty list means the config may start."""
    problems = []
    for name in ("SECRET_KEY", "JWT_SECRET_KEY"):
        value = config.get(name) or ""
        if value.startswith(PLACEHOLDER_PREFIXES) or len(value) < MIN_SECRET_LENGTH:
            problems.append(f"{name} must be a unique random value of at least "
                            f"{MIN_SECRET_LENGTH} characters.")
    # Separate keys mean a leak of one (e.g. via a logged session cookie
    # secret) cannot be used to forge login tokens, and vice versa.
    if config.get("SECRET_KEY") and config.get("SECRET_KEY") == config.get("JWT_SECRET_KEY"):
        problems.append("SECRET_KEY and JWT_SECRET_KEY must be different values.")
    database_url = config.get("SQLALCHEMY_DATABASE_URI") or ""
    if database_url == dev_database_url or database_url.startswith("sqlite"):
        problems.append("Set DATABASE_URL to the production PostgreSQL database.")
    return problems + deployment_problems(config)


def check_production_settings(config, dev_database_url: str, logger=None) -> None:
    if logger is not None:
        for warning in deployment_warnings(config):
            logger.warning("Deployment warning: %s", warning)
    problems = production_problems(config, dev_database_url)
    if problems:
        raise RuntimeError("Refusing to start with unsafe settings: " + " ".join(problems))
