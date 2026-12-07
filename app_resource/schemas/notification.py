
from datetime import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
)


class NotificationResponseSchemaMB(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    title: str
    message: str
    notification_type: str
    related_resource_type: str | None
    related_resource_id: int | None
    is_read: bool
    read_at: datetime | None
    created_at: datetime


class NotificationListResponseSchemaMB(BaseModel):

    items: list[NotificationResponseSchemaMB]
    total: int
    page: int
    page_size: int
    pages: int


class NotificationReadSchemaMB(BaseModel):

    is_read: bool = Field(default=True)
