from pydantic import BaseModel, EmailStr, Field


class AccountCreate(BaseModel):
    owner_name: str = Field(
        min_length=3,
        max_length=120,
        description="Account holder full name.",
    )
    email: EmailStr = Field(description="Unique email used for authentication.")
    password: str = Field(min_length=6, max_length=128, description="Account password.")


class LoginRequest(BaseModel):
    email: EmailStr = Field(description="Registered account email.")
    password: str = Field(min_length=6, max_length=128, description="Account password.")


class RefreshRequest(BaseModel):
    refresh_token: str = Field(min_length=16, description="Refresh JWT token.")
