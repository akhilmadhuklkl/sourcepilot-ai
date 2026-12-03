from sourcepilot_api.auth import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
from sourcepilot_api.main import require_user


def test_password_hashing_and_tokens() -> None:
    stored = hash_password("correct horse battery staple")
    assert verify_password("correct horse battery staple", stored)
    assert not verify_password("wrong password", stored)
    token = create_access_token("user-1", "user@example.com")
    assert decode_access_token(token)["sub"] == "user-1"


def test_auth_can_be_enabled(monkeypatch) -> None:
    monkeypatch.setenv("AUTH_REQUIRED", "true")
    token = create_access_token("user-1", "user@example.com")
    assert require_user("Bearer " + token)["sub"] == "user-1"
