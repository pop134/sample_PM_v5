import pytest

from app.core.config import DEFAULT_SECRET_KEY, Settings
from app.main import create_app


def test_production_rejects_default_secret():
    settings = Settings(environment="production", secret_key=DEFAULT_SECRET_KEY)
    with pytest.raises(RuntimeError):
        settings.check_runtime_ready()


def test_production_accepts_strong_secret():
    settings = Settings(environment="production", secret_key="a-very-strong-secret")
    settings.check_runtime_ready()  # does not raise


def test_development_allows_default_secret():
    Settings(environment="development").check_runtime_ready()


def test_page_size_bounds_enforced():
    settings = Settings(default_page_size=50, max_page_size=10)
    with pytest.raises(RuntimeError):
        settings.check_runtime_ready()


def test_create_app_fails_fast_in_bad_production():
    settings = Settings(environment="production", secret_key=DEFAULT_SECRET_KEY)
    with pytest.raises(RuntimeError):
        create_app(settings)


def test_create_app_ok_in_good_production():
    settings = Settings(environment="production", secret_key="strong-secret-value")
    app = create_app(settings)
    assert app is not None
