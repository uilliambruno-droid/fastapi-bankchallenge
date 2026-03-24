from datetime import UTC, datetime
from decimal import ROUND_HALF_UP, Decimal

from src.database import database
from src.exceptions import ConflictError
from src.models.account import accounts
from src.models.enums import TransactionType
from src.models.transaction import transactions
from src.schemas.transaction import TransactionCreate
from src.services.account import get_account_by_id
from src.types import AccountRecord, TransactionRecord

TWOPLACES = Decimal("0.01")


def _normalize_amount(amount: Decimal) -> Decimal:
    return amount.quantize(TWOPLACES, rounding=ROUND_HALF_UP)


async def create_transaction(
    payload: TransactionCreate,
    current_account: AccountRecord,
) -> TransactionRecord:
    amount = _normalize_amount(payload.amount)

    async with database.transaction():
        fresh_account = await get_account_by_id(int(current_account["id"]))
        current_balance = Decimal(str(fresh_account["balance"]))

        if (
            payload.transaction_type == TransactionType.withdrawal
            and current_balance < amount
        ):
            raise ConflictError("Insufficient balance for this withdrawal")

        new_balance = current_balance + amount
        if payload.transaction_type == TransactionType.withdrawal:
            new_balance = current_balance - amount

        await database.execute(
            accounts.update()
            .where(accounts.c.id == fresh_account["id"])
            .values(balance=new_balance)
        )
        transaction_id = await database.execute(
            transactions.insert().values(
                account_id=fresh_account["id"],
                transaction_type=payload.transaction_type,
                amount=amount,
                description=payload.description,
                created_at=datetime.now(UTC),
            )
        )

    query = transactions.select().where(transactions.c.id == int(transaction_id))
    return await database.fetch_one(query)


async def get_statement(current_account: AccountRecord) -> dict[str, object]:
    fresh_account = await get_account_by_id(int(current_account["id"]))
    query = (
        transactions.select()
        .where(transactions.c.account_id == fresh_account["id"])
        .order_by(transactions.c.created_at.desc(), transactions.c.id.desc())
    )
    statement_transactions = await database.fetch_all(query)
    return {
        "account_id": fresh_account["id"],
        "owner_name": fresh_account["owner_name"],
        "balance": fresh_account["balance"],
        "transactions": statement_transactions,
    }
