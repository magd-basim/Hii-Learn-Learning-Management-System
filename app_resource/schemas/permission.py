from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class PermissionCreateSchemaMB(BaseModel):

    code: str = Field(
        min_length=3,
        max_length=150,
        pattern=r"^[a-z][a-z0-9_.]*$",
    )

    resource: str = Field(
        min_length=2,
        max_length=100,
    )

    action: str = Field(
        min_length=2,
        max_length=100,
    )

    description: str | None = None


class PermissionUpdateSchemaMB(BaseModel):

    resource: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
    )

    action: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
    )

    description: str | None = None

    is_active: bool | None = None


class PermissionResponseSchemaMB(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    resource: str
    action: str
    description: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime


class RolePermissionAssignmentSchemaMB(BaseModel):

    role_id: int
    permission_id: int


class EffectivePermissionResponseSchemaMB(BaseModel):

    code: str
    resource: str
    action: str