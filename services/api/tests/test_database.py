from sourcepilot_api.database import Base


def test_database_schema_contains_core_tables() -> None:
    assert {"users", "documents", "conversations", "messages"}.issubset(Base.metadata.tables)
