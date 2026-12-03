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
