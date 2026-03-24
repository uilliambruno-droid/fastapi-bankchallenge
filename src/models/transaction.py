from datetime import datetime

import sqlalchemy as sa

from src.database import metadata
from src.models.enums import TransactionType

transactions = sa.Table(
    "transactions",
    metadata,
    sa.Column("id", sa.Integer, primary_key=True),
    sa.Column(
        "account_id",
        sa.Integer,
        sa.ForeignKey("accounts.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    ),
    sa.Column(
        "transaction_type",
        sa.Enum(TransactionType, name="transaction_type"),
        nullable=False,
    ),
    sa.Column("amount", sa.Numeric(12, 2), nullable=False),
    sa.Column("description", sa.String(255), nullable=True),
    sa.Column(
        "created_at",
        sa.DateTime(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        server_default=sa.func.now(),
    ),
)
