
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ExternalLoginResponseSchemaMB(BaseModel):

    message: str

    access_token: str | None = None

    refresh_token: str | None = None

    token_type: str = "bearer"

    expires_in: int | None = None

    linked: bool = False

    requires_two_factor: bool = False

    challenge_token: str | None = None

    method: str | None = None


class ExternalAccountResponseSchemaMB(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    provider: str
    provider_email: str
    created_at: datetime


class ExternalAccountUnlinkSchemaMB(BaseModel):

    account_id: int = Field(gt=0)
