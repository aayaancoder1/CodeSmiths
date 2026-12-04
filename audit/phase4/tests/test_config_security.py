import pytest
from pydantic import ValidationError

from app.config.config import Settings


def test_production_rejects_placeholder_credentials():
    with pytest.raises(ValidationError, match="Production requires"):
        Settings(_env_file=None, ENVIRONMENT="production", POSTGRES_PASSWORD="postgres")


def test_production_accepts_supplied_credentials():
    settings = Settings(
        _env_file=None,
        ENVIRONMENT="production",
        SECRET_KEY="a" * 32,
        POSTGRES_PASSWORD="local-test-only-password",
        FRONTEND_ORIGIN="https://app.example.test",
    )
    assert settings.ENVIRONMENT == "production"


def test_session_lifetime_is_bounded():
    with pytest.raises(ValidationError):
        Settings(_env_file=None, ACCESS_TOKEN_EXPIRE_MINUTES=10080)
