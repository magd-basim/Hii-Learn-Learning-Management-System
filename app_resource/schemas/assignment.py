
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


AssignmentStatus = Literal[
    "draft",
    "published",
    "closed",
]


class AssignmentCreateSchemaMB(BaseModel):

    title: str = Field(
        min_length=3,
        max_length=200,
    )

    description: str | None = Field(
        default=None,
        max_length=5000,
    )

    instructions: str = Field(
        min_length=5,
        max_length=20000,
    )

    lesson_id: int | None = Field(
        default=None,
        gt=0,
    )

    max_score: Decimal = Field(
        gt=0,
        max_digits=8,
        decimal_places=2,
    )

    due_date: datetime | None = None

    allow_late_submission: bool = False

    allow_resubmission: bool = False

    max_attempts: int = Field(
        default=1,
        ge=1,
    )

    @field_validator("title", "instructions")
    @classmethod
    def validate_required_textMB(
        cls,
        value: str,
    ) -> str:

        normalized_value = value.strip()

        if not normalized_value:
            raise ValueError(
                "This field cannot be empty"
            )

        return normalized_value

    @field_validator("description")
    @classmethod
    def validate_descriptionMB(
        cls,
        value: str | None,
    ) -> str | None:

        if value is None:
            return None

        normalized_value = value.strip()

        return normalized_value or None

    @field_validator("due_date")
    @classmethod
    def validate_due_dateMB(
        cls,
        value: datetime | None,
    ) -> datetime | None:

        if value is not None and value.tzinfo is None:
            raise ValueError(
                "Due date must include timezone information"
            )

        return value


class AssignmentUpdateSchemaMB(BaseModel):

    title: str | None = Field(
        default=None,
        min_length=3,
        max_length=200,
    )

    description: str | None = Field(
        default=None,
        max_length=5000,
    )

    instructions: str | None = Field(
        default=None,
        min_length=5,
        max_length=20000,
    )

    lesson_id: int | None = Field(
        default=None,
        gt=0,
    )

    max_score: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=8,
        decimal_places=2,
    )

    due_date: datetime | None = None

    allow_late_submission: bool | None = None

    allow_resubmission: bool | None = None

    max_attempts: int | None = Field(
        default=None,
        ge=1,
    )

    @field_validator("title", "instructions")
    @classmethod
    def validate_optional_required_textMB(
        cls,
        value: str | None,
    ) -> str | None:

        if value is None:
            return None

        normalized_value = value.strip()

        if not normalized_value:
            raise ValueError(
                "This field cannot be empty"
            )

        return normalized_value

    @field_validator("description")
    @classmethod
    def validate_optional_descriptionMB(
        cls,
        value: str | None,
    ) -> str | None:

        if value is None:
            return None

        normalized_value = value.strip()

        return normalized_value or None

    @field_validator("due_date")
    @classmethod
    def validate_optional_due_dateMB(
        cls,
        value: datetime | None,
    ) -> datetime | None:

        if value is not None and value.tzinfo is None:
            raise ValueError(
                "Due date must include timezone information"
            )

        return value

    @model_validator(mode="after")
    def validate_update_dataMB(self):

        if not self.model_fields_set:
            raise ValueError(
                "At least one field must be provided"
            )

        required_non_null_fields = {
            "title",
            "instructions",
            "max_score",
            "allow_late_submission",
            "allow_resubmission",
            "max_attempts",
        }

        for field_name in required_non_null_fields:

            if (
                field_name in self.model_fields_set
                and getattr(self, field_name) is None
            ):
                raise ValueError(
                    f"{field_name} cannot be null"
                )

        return self


class AssignmentStatusUpdateSchemaMB(BaseModel):

    status: AssignmentStatus


class AssignmentResponseSchemaMB(BaseModel):

    model_config = ConfigDict(
        from_attributes=True,
    )

    id: int
    course_id: int
    lesson_id: int | None
    created_by: int
    title: str
    description: str | None
    instructions: str
    max_score: Decimal
    due_date: datetime | None
    allow_late_submission: bool
    allow_resubmission: bool
    max_attempts: int
    status: AssignmentStatus
    created_at: datetime
    updated_at: datetime


class AssignmentListResponseSchemaMB(BaseModel):

    items: list[AssignmentResponseSchemaMB]
    total: int
    page: int
    page_size: int
    pages: int
