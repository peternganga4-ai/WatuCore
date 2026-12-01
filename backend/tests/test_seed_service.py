import pytest

from app.services.seed_service import seed_development


def test_seed_development_rejects_production_app():
    class ProductionApp:
        debug = False
        testing = False

    with pytest.raises(RuntimeError, match="only available in development or testing"):
        seed_development(ProductionApp())
