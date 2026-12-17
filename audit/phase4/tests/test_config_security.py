import pytest
from pydantic import ValidationError
from fastapi.testclient import TestClient

from app.config.config import Settings
from app.config.config import settings as active_settings
from app.main import app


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
        DEBUG=False,
    )
    assert settings.ENVIRONMENT == "production"


def test_signing_key_can_be_loaded_from_mounted_secret(tmp_path, monkeypatch):
    monkeypatch.delenv("SECRET_KEY", raising=False)
    (tmp_path / "SECRET_KEY").write_text("s" * 48)
    loaded = Settings(_env_file=None, _secrets_dir=tmp_path)
    assert loaded.SECRET_KEY == "s" * 48


@pytest.mark.parametrize("origin", [
    "http://app.example.test", "https://localhost", "https://127.0.0.1",
    "https://app.example.test/path", "https://app.example.test?token=secret",
    "https://user:pass@app.example.test", "https://app.example.test/",
])
def test_production_rejects_unsafe_browser_origin(origin):
    with pytest.raises(ValidationError, match="HTTPS FRONTEND_ORIGIN"):
        Settings(_env_file=None, ENVIRONMENT="production", SECRET_KEY="a" * 32,
                 POSTGRES_PASSWORD="local-test-only-password", FRONTEND_ORIGIN=origin, DEBUG=False)


def test_production_rejects_debug_mode():
    with pytest.raises(ValidationError, match="DEBUG=false"):
        Settings(_env_file=None, ENVIRONMENT="production", SECRET_KEY="a" * 32,
                 POSTGRES_PASSWORD="local-test-only-password", FRONTEND_ORIGIN="https://app.example.test")


def test_cors_uses_the_same_configured_origin_as_browser_session_protection():
    client = TestClient(app)
    allowed = client.options("/auth/login", headers={
        "Origin": active_settings.FRONTEND_ORIGIN, "Access-Control-Request-Method": "POST",
    })
    assert allowed.status_code == 200
    assert allowed.headers["access-control-allow-origin"] == active_settings.FRONTEND_ORIGIN

    denied = client.options("/auth/login", headers={
        "Origin": "https://untrusted.example.test", "Access-Control-Request-Method": "POST",
    })
    assert denied.status_code == 400


def test_session_lifetime_is_bounded():
    with pytest.raises(ValidationError):
        Settings(_env_file=None, ACCESS_TOKEN_EXPIRE_MINUTES=10080)
