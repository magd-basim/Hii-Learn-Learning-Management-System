from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class RoleHierarchyCreateSchemaMB(BaseModel):

    parent_role_id: int = Field(gt=0)
    child_role_id: int = Field(gt=0)


class RoleHierarchyResponseSchemaMB(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    parent_role_id: int
    child_role_id: int


class UserPermissionGrantSchemaMB(BaseModel):

    user_id: int = Field(gt=0)
    permission_id: int = Field(gt=0)
    scope_type: str = Field(pattern=r"^(system|course)$")
    scope_id: int | None = Field(default=None, gt=0)
    expires_at: datetime | None = None
    grant_reason: str | None = Field(default=None, max_length=1000)


class UserPermissionResponseSchemaMB(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    permission_id: int
    scope_type: str
    scope_id: int | None
    granted_by: int | None
    grant_reason: str | None
    expires_at: datetime | None
    is_active: bool
    created_at: datetime


class PermissionDenialCreateSchemaMB(BaseModel):

    user_id: int = Field(gt=0)
    permission_id: int = Field(gt=0)
    scope_type: str = Field(pattern=r"^(system|course)$")
    scope_id: int | None = Field(default=None, gt=0)
    reason: str = Field(min_length=5, max_length=1000)
    expires_at: datetime | None = None


class PermissionDenialResponseSchemaMB(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    permission_id: int
    scope_type: str
    scope_id: int | None
    reason: str
    created_by: int | None
    expires_at: datetime | None
    is_active: bool
    created_at: datetime