from datetime import datetime

from pydantic import BaseModel, ConfigDict


class UserSessionResponseSchemaMB(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    session_key: str
    device_name: str | None
    device_type: str | None
    user_agent: str | None
    ip_address: str | None
    created_at: datetime
    last_activity_at: datetime
    expires_at: datetime


class SessionActionResponseSchemaMB(BaseModel):

    message: str
    revoked_count: int | None = None