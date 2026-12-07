
from datetime import datetime
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)


SubmissionStatus = Literal[
    "submitted",
    "under_review",
    "graded",
    "returned",
]


class SubmissionCreateSchemaMB(BaseModel):

    text_answer: str | None = Field(
        default=None,
        max_length=50000,
    )

    file_ids: list[int] = Field(
        default_factory=list,
    )

    @field_validator("text_answer")
    @classmethod
    def validate_text_answerMB(
        cls,
        value: str | None,
    ) -> str | None:

        if value is None:
            return None

        normalized_value = value.strip()

        return normalized_value or None

    @field_validator("file_ids")
    @classmethod
    def validate_file_idsMB(
        cls,
        value: list[int],
    ) -> list[int]:

        if any(file_id <= 0 for file_id in value):
            raise ValueError(
                "File IDs must be positive"
            )

        if len(value) != len(set(value)):
            raise ValueError(
                "Duplicate file IDs are not allowed"
            )

        return value

    @model_validator(mode="after")
    def validate_submission_contentMB(self):

        if not self.text_answer and not self.file_ids:
            raise ValueError(
                "A submission must contain text or at least one file"
            )

        return self


class SubmissionUpdateSchemaMB(BaseModel):

    text_answer: str | None = Field(
        default=None,
        max_length=50000,
    )

    file_ids: list[int] | None = None

    @field_validator("text_answer")
    @classmethod
    def normalize_text_answerMB(
        cls,
        value: str | None,
    ) -> str | None:

        if value is None:
            return None

        normalized_value = value.strip()

        return normalized_value or None

    @field_validator("file_ids")
    @classmethod
    def validate_update_file_idsMB(
        cls,
        value: list[int] | None,
    ) -> list[int] | None:

        if value is None:
            return None

        if any(file_id <= 0 for file_id in value):
            raise ValueError(
                "File IDs must be positive"
            )

        if len(value) != len(set(value)):
            raise ValueError(
                "Duplicate file IDs are not allowed"
            )

        return value

    @model_validator(mode="after")
    def validate_submission_updateMB(self):

        if not self.model_fields_set:
            raise ValueError(
                "At least one field must be provided"
            )

        return self


class SubmissionFileResponseSchemaMB(BaseModel):

    model_config = ConfigDict(
        from_attributes=True,
    )

    id: int
    submission_id: int
    file_id: int
    created_at: datetime


class SubmissionResponseSchemaMB(BaseModel):

    model_config = ConfigDict(
        from_attributes=True,
    )

    id: int
    assignment_id: int
    student_id: int
    attempt_number: int
    text_answer: str | None
    submitted_at: datetime
    is_late: bool
    status: SubmissionStatus
    created_at: datetime
    updated_at: datetime
    submission_files: list[SubmissionFileResponseSchemaMB] = Field(
        default_factory=list
    )


class SubmissionListResponseSchemaMB(BaseModel):

    items: list[SubmissionResponseSchemaMB]
    total: int
    page: int
    page_size: int
    pages: int
