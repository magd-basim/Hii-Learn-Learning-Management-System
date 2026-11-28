
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class UserProfileUpdateSchemaMB(BaseModel):

    profile_picture: str | None = Field(default=None, max_length=500)
    phone_number: str | None = Field(default=None, max_length=30)
    bio: str | None = None
    date_of_birth: date | None = None


class UserProfileResponseSchemaMB(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    profile_picture: str | None
    phone_number: str | None
    bio: str | None
    date_of_birth: date | None
    created_at: datetime
    updated_at: datetime
