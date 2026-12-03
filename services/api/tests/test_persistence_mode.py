from sourcepilot_api.main import database_enabled


def test_json_is_the_safe_default(monkeypatch) -> None:
    monkeypatch.delenv("PERSISTENCE_MODE", raising=False)
    assert database_enabled() is False


def test_sqlalchemy_mode_can_be_enabled(monkeypatch) -> None:
    monkeypatch.setenv("PERSISTENCE_MODE", "sqlalchemy")
    assert database_enabled() is True
