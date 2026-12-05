
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserRegisterSchemaMB(BaseModel):

    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)


class UserLoginSchemaMB(BaseModel):

    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class TokenResponseSchemaMB(BaseModel):

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class TwoFactorLoginChallengeResponseSchemaMB(BaseModel):

    requires_two_factor: bool = True
    challenge_token: str
    method: str
    expires_in: int


class RefreshTokenRequestSchemaMB(BaseModel):

    refresh_token: str


class LogoutResponseSchemaMB(BaseModel):

    message: str


class UserAuthResponseSchemaMB(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: EmailStr
    first_name: str
    last_name: str


class TwoFactorLoginVerifySchemaMB(BaseModel):

    challenge_token: str = Field(
        min_length=20,
        max_length=200,
    )

    code: str | None = Field(
        default=None,
        min_length=6,
        max_length=6,
    )

    recovery_code: str | None = Field(
        default=None,
        min_length=5,
        max_length=100,
    )
