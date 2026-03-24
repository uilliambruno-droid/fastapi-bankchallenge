from collections.abc import Mapping
from datetime import UTC, datetime
from decimal import Decimal

from src.database import database
from src.exceptions import ConflictError, NotFoundError, UnauthorizedError
from src.models.account import accounts
from src.schemas.auth import AccountCreate, LoginRequest
from src.types import AccountRecord
from src.utils.auth import hash_password, verify_password


async def _fetch_account_by_email(email: str) -> AccountRecord | None:
    query = accounts.select().where(accounts.c.email == email)
    return await database.fetch_one(query)


async def get_account_by_id(account_id: int) -> AccountRecord:
    query = accounts.select().where(accounts.c.id == account_id)
    account = await database.fetch_one(query)
    if account is None:
        raise NotFoundError("Account not found")
    return account


async def create_account(payload: AccountCreate) -> AccountRecord:
    existing_account = await _fetch_account_by_email(payload.email)
    if existing_account is not None:
        raise ConflictError("An account with this email already exists")

    query = accounts.insert().values(
        owner_name=payload.owner_name,
        email=payload.email,
        password_hash=hash_password(payload.password),
        balance=Decimal("0.00"),
        created_at=datetime.now(UTC),
    )
    account_id = await database.execute(query)
    return await get_account_by_id(int(account_id))


async def authenticate_account(payload: LoginRequest) -> AccountRecord:
    account = await _fetch_account_by_email(payload.email)
    if account is None or not verify_password(
        payload.password, account["password_hash"]
    ):
        raise UnauthorizedError("Invalid email or password")
    return account


def serialize_account_identity(account: Mapping[str, object]) -> str:
    return str(account["id"])
