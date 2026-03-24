from datetime import datetime
from decimal import Decimal

import sqlalchemy as sa

from src.database import metadata

accounts = sa.Table(
    "accounts",
    metadata,
    sa.Column("id", sa.Integer, primary_key=True),
    sa.Column("owner_name", sa.String(120), nullable=False),
    sa.Column("email", sa.String(255), nullable=False, unique=True, index=True),
    sa.Column("password_hash", sa.String(255), nullable=False),
    sa.Column(
        "balance",
        sa.Numeric(12, 2),
        nullable=False,
        server_default=sa.text("0.00"),
        default=Decimal("0.00"),
    ),
    sa.Column(
        "created_at",
        sa.DateTime(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        server_default=sa.func.now(),
    ),
)
