import jwt

from src.config import settings
from src.utils.auth import (
    create_access_token,
    create_refresh_token,
    decode_access_token,
    decode_refresh_token,
    hash_password,
    verify_password,
)


def test_hash_and_verify_password() -> None:
    password_hash = hash_password("secret123")

    assert verify_password("secret123", password_hash)
    assert not verify_password("wrong-password", password_hash)


def test_access_token_contains_required_claims() -> None:
    token = create_access_token({"sub": "1", "email": "maria@example.com"})
    payload = decode_access_token(token)

    assert payload is not None
    assert payload["sub"] == "1"
    assert payload["email"] == "maria@example.com"
    assert payload["token_type"] == "access"
    assert payload["iss"] == settings.jwt_issuer
    assert payload["aud"] == settings.jwt_audience
    assert "jti" in payload


def test_refresh_token_only_decodes_as_refresh() -> None:
    token = create_refresh_token({"sub": "2"})

    assert decode_refresh_token(token) is not None
    assert decode_access_token(token) is None


def test_secret_rotation_fallback(monkeypatch) -> None:
    old_secret = "legacy-secret-rotation-key-1234567890"
    new_secret = "new-secret-rotation-key-123456789012"
    token = jwt.encode(
        {
            "sub": "10",
            "token_type": "access",
            "iss": settings.jwt_issuer,
            "aud": settings.jwt_audience,
        },
        old_secret,
        algorithm=settings.jwt_algorithm,
    )

    monkeypatch.setattr(settings, "jwt_secret_key", new_secret)
    monkeypatch.setattr(settings, "jwt_secret_key_fallbacks", [old_secret])

    payload = decode_access_token(token)
    assert payload is not None
    assert payload["sub"] == "10"
