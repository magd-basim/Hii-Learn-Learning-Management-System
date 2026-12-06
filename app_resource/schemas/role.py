from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class RoleCreateSchemaMB(BaseModel):

    name: str = Field(
        min_length=2,
        max_length=100,
    )

    code: str = Field(
        min_length=2,
        max_length=100,
        pattern=r"^[a-z][a-z0-9_]*$",
    )

    description: str | None = None

    scope_type: str = Field(
        pattern=r"^(system|course)$",
    )


class RoleUpdateSchemaMB(BaseModel):

    name: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
    )

    description: str | None = None

    is_active: bool | None = None


class RoleResponseSchemaMB(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    code: str
    description: str | None
    scope_type: str
    is_system: bool
    is_active: bool
    created_at: datetime
    updated_at: datetime


class UserRoleAssignmentCreateSchemaMB(BaseModel):

    user_id: int
    role_id: int
    scope_type: str = Field(
        pattern=r"^(system|course)$",
    )
    scope_id: int | None = Field(
        default=None,
        gt=0,
    )
    starts_at: datetime | None = None
    expires_at: datetime | None = None


class UserRoleAssignmentResponseSchemaMB(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    role_id: int
    scope_type: str
    scope_id: int | None
    assigned_by_user_id: int | None
    assigned_at: datetime
    starts_at: datetime | None
    expires_at: datetime | None
    is_active: bool