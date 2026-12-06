
from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)


CourseLevel = Literal[
    "beginner",
    "intermediate",
    "advanced",
    "all_levels",
]

CourseVisibility = Literal[
    "public",
    "unlisted",
    "private",
]


class CourseCreateSchemaMB(BaseModel):

    title: str = Field(
        min_length=3,
        max_length=200,
    )

    description: str = Field(
        min_length=10,
    )

    short_description: str | None = Field(
        default=None,
        max_length=500,
    )

    thumbnail_url: str | None = Field(
        default=None,
        max_length=1000,
    )

    level: CourseLevel = "all_levels"

    language: str = Field(
        default="ar",
        min_length=2,
        max_length=10,
    )

    price: Decimal = Field(
        default=Decimal("0.00"),
        ge=0,
        max_digits=10,
        decimal_places=2,
    )

    is_free: bool = True

    visibility: CourseVisibility = "private"

    @field_validator("title", "description")
    @classmethod
    def validate_required_textMB(cls, value: str) -> str:

        normalized_value = value.strip()

        if not normalized_value:
            raise ValueError("This field cannot be empty")

        return normalized_value

    @model_validator(mode="after")
    def validate_course_priceMB(self):

        if self.is_free and self.price != Decimal("0.00"):
            raise ValueError(
                "Free courses must have a zero price"
            )

        if not self.is_free and self.price <= 0:
            raise ValueError(
                "Paid courses must have a price greater than zero"
            )

        return self


class CourseUpdateSchemaMB(BaseModel):

    title: str | None = Field(
        default=None,
        min_length=3,
        max_length=200,
    )

    description: str | None = Field(
        default=None,
        min_length=10,
    )

    short_description: str | None = Field(
        default=None,
        max_length=500,
    )

    thumbnail_url: str | None = Field(
        default=None,
        max_length=1000,
    )

    level: CourseLevel | None = None

    language: str | None = Field(
        default=None,
        min_length=2,
        max_length=10,
    )

    price: Decimal | None = Field(
        default=None,
        ge=0,
        max_digits=10,
        decimal_places=2,
    )

    is_free: bool | None = None

    visibility: CourseVisibility | None = None

    @model_validator(mode="after")
    def validate_course_updateMB(self):

        if self.title is not None and not self.title.strip():
            raise ValueError("Course title cannot be empty")

        if (
            self.description is not None
            and not self.description.strip()
        ):
            raise ValueError("Course description cannot be empty")

        if self.is_free is True and self.price not in (None, Decimal("0.00")):
            raise ValueError(
                "Free courses must have a zero price"
            )

        if self.is_free is False and self.price == Decimal("0.00"):
            raise ValueError(
                "Paid courses must have a price greater than zero"
            )

        return self


class CourseStatusUpdateSchemaMB(BaseModel):

    status: Literal["draft", "published", "archived"]


class CourseInstructorAssignmentSchemaMB(BaseModel):

    user_id: int = Field(gt=0)

    role_code: Literal[
        "instructor",
        "assistant_instructor",
    ] = "instructor"


class CourseResponseSchemaMB(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    slug: str
    description: str
    short_description: str | None
    thumbnail_url: str | None
    level: str
    language: str
    price: Decimal
    is_free: bool
    status: str
    visibility: str
    created_by: int
    published_at: datetime | None
    created_at: datetime
    updated_at: datetime


class CourseListResponseSchemaMB(BaseModel):

    items: list[CourseResponseSchemaMB]
    total: int
    page: int
    page_size: int
    pages: int
