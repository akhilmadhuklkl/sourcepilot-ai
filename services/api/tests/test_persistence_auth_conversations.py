from sourcepilot_api.main import database_enabled


def test_sqlalchemy_mode_is_shared_by_all_persistence_domains(monkeypatch) -> None:
    monkeypatch.setenv("PERSISTENCE_MODE", "sqlalchemy")
    assert database_enabled()
