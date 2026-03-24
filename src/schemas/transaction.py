from decimal import Decimal

from pydantic import BaseModel, Field

from src.models.enums import TransactionType


class TransactionCreate(BaseModel):
    transaction_type: TransactionType = Field(description="Transaction type: deposit or withdrawal.")
    amount: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2,
        description="Positive amount with up to two decimal places.",
    )
    description: str | None = Field(default=None, max_length=255, description="Optional transaction description.")
