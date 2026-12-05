
from pydantic import BaseModel, Field


class TwoFactorCodeRequestSchemaMB(BaseModel):

    code: str = Field(
        min_length=6,
        max_length=128,
    )


class TwoFactorSetupResponseSchemaMB(BaseModel):

    message: str


class TwoFactorEnableResponseSchemaMB(BaseModel):

    message: str
    recovery_codes: list[str]


class TwoFactorDisableResponseSchemaMB(BaseModel):

    message: str


class TwoFactorStatusResponseSchemaMB(BaseModel):

    is_enabled: bool
    method: str | None = None


class RecoveryCodesResponseSchemaMB(BaseModel):

    recovery_codes: list[str]
