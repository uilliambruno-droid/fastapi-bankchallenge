from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict

from src.models.enums import TransactionType


class TransactionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    account_id: int
    transaction_type: TransactionType
    amount: Decimal
    description: str | None
    created_at: datetime


class StatementOut(BaseModel):
    account_id: int
    owner_name: str
    balance: Decimal
    transactions: list[TransactionOut]
