import asyncio
from decimal import Decimal

import pytest

from src.exceptions import ConflictError, UnauthorizedError
from src.schemas.auth import AccountCreate, LoginRequest
from src.services import account as account_service


def test_create_account_raises_conflict_on_duplicate_email(monkeypatch) -> None:
    async def fake_fetch_by_email(_: str):
        return {"id": 1, "email": "maria@example.com"}

    monkeypatch.setattr(account_service, "_fetch_account_by_email", fake_fetch_by_email)

    with pytest.raises(ConflictError, match="already exists"):
        asyncio.run(
            account_service.create_account(
                AccountCreate(
                    owner_name="Maria Souza",
                    email="maria@example.com",
                    password="secret123",
                )
            )
        )


def test_authenticate_account_raises_unauthorized(monkeypatch) -> None:
    async def fake_fetch_by_email(_: str):
        return {"password_hash": "salt$hash"}

    monkeypatch.setattr(account_service, "_fetch_account_by_email", fake_fetch_by_email)
    monkeypatch.setattr(account_service, "verify_password", lambda _pw, _stored: False)

    with pytest.raises(UnauthorizedError, match="Invalid email or password"):
        asyncio.run(
            account_service.authenticate_account(
                LoginRequest(email="maria@example.com", password="wrong123")
            )
        )


def test_authenticate_account_with_malformed_hash_raises_unauthorized(monkeypatch) -> None:
    async def fake_fetch_by_email(_: str):
        return {"password_hash": "invalid-format"}

    monkeypatch.setattr(account_service, "_fetch_account_by_email", fake_fetch_by_email)

    with pytest.raises(UnauthorizedError, match="Invalid email or password"):
        asyncio.run(
            account_service.authenticate_account(
                LoginRequest(email="maria@example.com", password="wrong123")
            )
        )


def test_serialize_account_identity() -> None:
    assert account_service.serialize_account_identity({"id": Decimal("5")}) == "5"
