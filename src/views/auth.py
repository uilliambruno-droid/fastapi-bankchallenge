from pydantic import BaseModel, Field


class TokenOut(BaseModel):
    access_token: str = Field(description="Bearer JWT access token.")
    refresh_token: str | None = Field(default=None, description="JWT refresh token.")
    token_type: str = Field(default="bearer")
