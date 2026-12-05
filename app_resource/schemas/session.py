from datetime import datetime

from pydantic import BaseModel, ConfigDict


class UserSessionResponseSchemaMB(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    session_key: str
    device_name: str | None
    ip_address: str | None
    created_at: datetime
    last_activity_at: datetime
    expires_at: datetime


class SessionActionResponseSchemaMB(BaseModel):

    message: str