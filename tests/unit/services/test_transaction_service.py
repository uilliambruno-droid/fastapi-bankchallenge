import asyncio
from decimal import Decimal

import pytest

from src.exceptions import ConflictError
from src.models.enums import TransactionType
from src.schemas.transaction import TransactionCreate
from src.services import transaction as transaction_service


class _DummyTransactionContext:
    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):
        return False


class _DummyDatabase:
    def transaction(self):
        return _DummyTransactionContext()


def test_normalize_amount_rounding() -> None:
    assert transaction_service._normalize_amount(Decimal("10.005")) == Decimal("10.01")


def test_create_transaction_raises_conflict_when_insufficient_balance(monkeypatch) -> None:
    async def fake_get_account_by_id(_: int):
        return {"id": 1, "balance": Decimal("5.00")}

    monkeypatch.setattr(transaction_service, "database", _DummyDatabase())
    monkeypatch.setattr(transaction_service, "get_account_by_id", fake_get_account_by_id)

    with pytest.raises(ConflictError, match="Insufficient balance"):
        asyncio.run(
            transaction_service.create_transaction(
                TransactionCreate(
                    transaction_type=TransactionType.withdrawal,
                    amount=Decimal("10.00"),
                    description="ATM",
                ),
                {"id": 1},
            )
        )
