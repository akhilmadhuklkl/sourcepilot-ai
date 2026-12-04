import pytest

from sourcepilot_api.main import validate_runtime_config


def test_production_rejects_json_persistence(monkeypatch) -> None:
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("PERSISTENCE_MODE", "json")
    with pytest.raises(RuntimeError, match="Production requires"):
        validate_runtime_config()


def test_development_allows_json_persistence(monkeypatch) -> None:
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("PERSISTENCE_MODE", "json")
    validate_runtime_config()


def test_production_requires_authentication(monkeypatch) -> None:
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("PERSISTENCE_MODE", "sqlalchemy")
    monkeypatch.setenv("AUTH_REQUIRED", "false")
    monkeypatch.setenv("JWT_SECRET", "a-long-test-secret")
    with pytest.raises(RuntimeError, match="AUTH_REQUIRED=true"):
        validate_runtime_config()


def test_production_rejects_default_jwt_secret(monkeypatch) -> None:
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("PERSISTENCE_MODE", "sqlalchemy")
    monkeypatch.setenv("AUTH_REQUIRED", "true")
    monkeypatch.setenv("JWT_SECRET", "local-development-secret-change-me")
    with pytest.raises(RuntimeError, match="non-default JWT_SECRET"):
        validate_runtime_config()
