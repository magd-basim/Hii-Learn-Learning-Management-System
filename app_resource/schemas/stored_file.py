
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class StoredFileResponseSchemaMB(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    original_name: str
    mime_type: str
    file_extension: str
    file_size: int
    storage_provider: str
    created_at: datetime


class StoredFileUploadResponseSchemaMB(BaseModel):

    file: StoredFileResponseSchemaMB
    file_url: str


class StoredFileListResponseSchemaMB(BaseModel):

    items: list[StoredFileResponseSchemaMB]
    total: int
