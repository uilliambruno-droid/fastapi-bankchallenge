import hashlib
import hmac
import secrets
from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
from jwt import InvalidTokenError

from src.config import settings


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    password_hash = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt.encode("utf-8"),
        n=2**14,
        r=8,
        p=1,
    ).hex()
    return f"{salt}${password_hash}"


def verify_password(password: str, stored_password: str) -> bool:
    try:
        salt, expected_hash = stored_password.split("$", maxsplit=1)
    except ValueError:
        return False

    password_hash = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt.encode("utf-8"),
        n=2**14,
        r=8,
        p=1,
    ).hex()
    return hmac.compare_digest(password_hash, expected_hash)


def _create_token(
    data: dict[str, Any],
    token_type: str,
    expires_minutes: int,
    expires_delta: timedelta | None = None,
) -> str:
    payload = data.copy()
    now = datetime.now(UTC)
    expire = now + (expires_delta or timedelta(minutes=expires_minutes))
    payload.update(
        {
            "exp": expire,
            "iat": now,
            "iss": settings.jwt_issuer,
            "aud": settings.jwt_audience,
            "jti": secrets.token_urlsafe(16),
            "token_type": token_type,
        }
    )
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def create_access_token(data: dict[str, Any], expires_delta: timedelta | None = None) -> str:
    return _create_token(
        data=data,
        token_type="access",
        expires_minutes=settings.access_token_expire_minutes,
        expires_delta=expires_delta,
    )


def create_refresh_token(data: dict[str, Any], expires_delta: timedelta | None = None) -> str:
    return _create_token(
        data=data,
        token_type="refresh",
        expires_minutes=settings.refresh_token_expire_minutes,
        expires_delta=expires_delta,
    )


def decode_access_token(token: str) -> dict | None:
    payload = _decode_token(token)
    if payload is None or payload.get("token_type") != "access":
        return None
    return payload


def decode_refresh_token(token: str) -> dict | None:
    payload = _decode_token(token)
    if payload is None or payload.get("token_type") != "refresh":
        return None
    return payload


def _decode_token(token: str) -> dict[str, Any] | None:
    candidate_secrets = [settings.jwt_secret_key, *settings.jwt_secret_key_fallbacks]
    for secret in candidate_secrets:
        try:
            return jwt.decode(
                token,
                secret,
                algorithms=[settings.jwt_algorithm],
                issuer=settings.jwt_issuer,
                audience=settings.jwt_audience,
            )
        except InvalidTokenError:
            continue
    return None
