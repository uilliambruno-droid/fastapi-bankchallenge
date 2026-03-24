from fastapi import APIRouter, HTTPException, status

from src.schemas.auth import AccountCreate, LoginRequest, RefreshRequest
from src.services.account import (
    authenticate_account,
    create_account,
    serialize_account_identity,
)
from src.utils.auth import (
    create_access_token,
    create_refresh_token,
    decode_refresh_token,
)
from src.views.account import AccountOut
from src.views.auth import TokenOut

router = APIRouter(prefix="/auth")


@router.post(
    "/register",
    response_model=AccountOut,
    status_code=status.HTTP_201_CREATED,
    summary="Register a bank account",
    description="Create a new current account with zero initial balance.",
)
async def register_account(payload: AccountCreate):
    return await create_account(payload)


@router.post(
    "/login",
    response_model=TokenOut,
    summary="Authenticate an account",
    description="Authenticate with email and password and receive a Bearer JWT.",
)
async def login(payload: LoginRequest):
    account = await authenticate_account(payload)
    identity = serialize_account_identity(account)

    return TokenOut(
        access_token=create_access_token({"sub": identity, "email": account["email"]}),
        refresh_token=create_refresh_token({"sub": identity}),
        token_type="bearer",
    )


@router.post(
    "/refresh",
    response_model=TokenOut,
    summary="Refresh authentication token",
    description="Issue a new access token from a valid refresh token.",
)
async def refresh(payload: RefreshRequest) -> TokenOut:
    token_payload = decode_refresh_token(payload.refresh_token)
    if token_payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    subject = token_payload.get("sub")
    if subject is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token payload",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return TokenOut(
        access_token=create_access_token({"sub": str(subject)}),
        refresh_token=create_refresh_token({"sub": str(subject)}),
        token_type="bearer",
    )
