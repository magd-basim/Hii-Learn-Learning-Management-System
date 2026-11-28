from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from app_resource.schemas.user_profile import UserProfileResponseSchemaMB
class UserCreateSchemaMB(BaseModel):

    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)


class UserUpdateSchemaMB(BaseModel):

    username: str | None = Field(default=None, min_length=3, max_length=50)
    email: EmailStr | None = None
    first_name: str | None = Field(default=None, min_length=1, max_length=100)
    last_name: str | None = Field(default=None, min_length=1, max_length=100)


class UserResponseSchemaMB(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: EmailStr
    first_name: str
    last_name: str
    is_active: bool
    is_verified: bool
    created_at: datetime
    updated_at: datetime
    profile: UserProfileResponseSchemaMB | None = None
