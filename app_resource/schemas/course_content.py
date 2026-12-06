
import re
from datetime import datetime
from typing import Literal
from urllib.parse import urlparse

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)


LessonContentType = Literal[
    "text",
    "video",
    "external",
]


class CourseSectionCreateSchemaMB(BaseModel):

    title: str = Field(
        min_length=2,
        max_length=200,
    )

    description: str | None = None

    @field_validator("title")
    @classmethod
    def validate_section_titleMB(cls, value: str):

        value = value.strip()

        if not value:
            raise ValueError("Section title cannot be empty")

        return value


class CourseSectionUpdateSchemaMB(BaseModel):

    title: str | None = Field(
        default=None,
        min_length=2,
        max_length=200,
    )

    description: str | None = None

    is_published: bool | None = None

    @field_validator("title")
    @classmethod
    def validate_section_update_titleMB(cls, value):

        if value is not None:
            value = value.strip()

            if not value:
                raise ValueError("Section title cannot be empty")

        return value


class CourseSectionResponseSchemaMB(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    course_id: int
    title: str
    description: str | None
    position: int
    is_published: bool
    created_at: datetime
    updated_at: datetime


class LessonCreateSchemaMB(BaseModel):

    title: str = Field(
        min_length=2,
        max_length=200,
    )

    description: str | None = None

    content: str | None = None

    content_type: LessonContentType = "text"

    video_url: str | None = Field(
        default=None,
        max_length=1000,
    )

    duration_minutes: int = Field(
        default=0,
        ge=0,
    )

    is_preview: bool = False

    @field_validator("title")
    @classmethod
    def validate_lesson_titleMB(cls, value: str):

        value = value.strip()

        if not value:
            raise ValueError("Lesson title cannot be empty")

        return value

    @field_validator("video_url")
    @classmethod
    def validate_video_urlMB(cls, value):

        if value is None:
            return value

        parsed_url = urlparse(value)

        if (
            parsed_url.scheme not in ("http", "https")
            or not parsed_url.netloc
        ):
            raise ValueError("Invalid video URL")

        return value

    @field_validator("content")
    @classmethod
    def validate_lesson_contentMB(cls, value):

        if value is not None:
            value = value.strip()

        return value


class LessonUpdateSchemaMB(BaseModel):

    title: str | None = Field(
        default=None,
        min_length=2,
        max_length=200,
    )

    description: str | None = None

    content: str | None = None

    content_type: LessonContentType | None = None

    video_url: str | None = Field(
        default=None,
        max_length=1000,
    )

    duration_minutes: int | None = Field(
        default=None,
        ge=0,
    )

    is_preview: bool | None = None

    @field_validator("title")
    @classmethod
    def validate_lesson_update_titleMB(cls, value):

        if value is not None:
            value = value.strip()

            if not value:
                raise ValueError("Lesson title cannot be empty")

        return value

    @field_validator("video_url")
    @classmethod
    def validate_lesson_update_video_urlMB(cls, value):

        if value is None:
            return value

        parsed_url = urlparse(value)

        if (
            parsed_url.scheme not in ("http", "https")
            or not parsed_url.netloc
        ):
            raise ValueError("Invalid video URL")

        return value


class LessonResponseSchemaMB(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    section_id: int
    title: str
    description: str | None
    content: str | None
    content_type: str
    video_url: str | None
    duration_minutes: int
    position: int
    is_preview: bool
    is_published: bool
    created_at: datetime
    updated_at: datetime


class LessonMaterialCreateSchemaMB(BaseModel):

    title: str = Field(
        min_length=2,
        max_length=200,
    )

    file_url: str = Field(
        min_length=8,
        max_length=1500,
    )

    file_type: str = Field(
        min_length=2,
        max_length=50,
    )

    file_size: int = Field(
        default=0,
        ge=0,
    )

    @field_validator("title")
    @classmethod
    def validate_material_titleMB(cls, value: str):

        value = value.strip()

        if not value:
            raise ValueError("Material title cannot be empty")

        return value

    @field_validator("file_url")
    @classmethod
    def validate_material_urlMB(cls, value: str):

        if re.fullmatch(
            r"/api/v1/files/[1-9][0-9]*/download",
            value,
        ):
            return value

        parsed_url = urlparse(value)

        if (
            parsed_url.scheme not in ("http", "https")
            or not parsed_url.netloc
        ):
            raise ValueError("Invalid material URL")

        return value


class LessonMaterialResponseSchemaMB(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    lesson_id: int
    title: str
    file_url: str
    file_type: str
    file_size: int
    created_at: datetime


class ContentReorderSchemaMB(BaseModel):

    item_ids: list[int] = Field(
        min_length=1,
        max_length=200,
    )

    @field_validator("item_ids")
    @classmethod
    def validate_reorder_idsMB(cls, value: list[int]):

        if any(item_id <= 0 for item_id in value):
            raise ValueError(
                "All content IDs must be positive integers"
            )

        if len(value) != len(set(value)):
            raise ValueError(
                "Duplicate IDs are not allowed in reorder requests"
            )

        return value
