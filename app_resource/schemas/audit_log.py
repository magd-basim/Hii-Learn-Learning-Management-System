from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AuditLogResponseSchemaMB(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int | None
    action: str
    resource_type: str | None
    resource_id: str | None
    description: str | None
    ip_address: str | None
    created_at: datetime