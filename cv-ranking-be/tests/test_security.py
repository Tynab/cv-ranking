from __future__ import annotations

import pytest

from app.security import create_access_token, decode_access_token, validate_secret_key


@pytest.mark.parametrize("value", [None, "", "short", "dev-secret-change-me", "change_me_for_signed_access_tokens"])
def test_weak_or_missing_secret_key_is_rejected(monkeypatch, value):
    if value is None:
        monkeypatch.delenv("SECRET_KEY", raising=False)
    else:
        monkeypatch.setenv("SECRET_KEY", value)
    with pytest.raises(RuntimeError):
        validate_secret_key()
    with pytest.raises(RuntimeError):
        create_access_token("user-1", "a@example.com")


def test_token_round_trip_with_strong_key(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "x" * 48)
    token = create_access_token("user-1", "a@example.com")
    assert decode_access_token(token)["sub"] == "user-1"

    monkeypatch.setenv("SECRET_KEY", "y" * 48)
    with pytest.raises(ValueError):
        decode_access_token(token)
