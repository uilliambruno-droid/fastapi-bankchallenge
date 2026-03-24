from fastapi import APIRouter, Depends, HTTPException, status

from src.dependencies import get_current_account
from src.exceptions import ConflictError
from src.schemas.transaction import TransactionCreate
from src.services.transaction import create_transaction, get_statement
from src.types import AccountRecord
from src.views.transaction import StatementOut, TransactionOut

router = APIRouter(prefix="/transactions")


@router.post(
    "",
    response_model=TransactionOut,
    status_code=status.HTTP_201_CREATED,
    summary="Create a transaction",
    description="Register a deposit or withdrawal for the authenticated account.",
)
async def create_account_transaction(
    payload: TransactionCreate,
    current_account: AccountRecord = Depends(get_current_account),
) -> TransactionOut:
    try:
        return await create_transaction(payload, current_account)
    except ConflictError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=exc.detail,
        ) from exc


@router.get(
    "/statement",
    response_model=StatementOut,
    summary="Get account statement",
    description=(
        "Return the authenticated account balance and all recorded transactions."
    ),
)
async def read_statement(
    current_account: AccountRecord = Depends(get_current_account),
) -> StatementOut:
    return await get_statement(current_account)
