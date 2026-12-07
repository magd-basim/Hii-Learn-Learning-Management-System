
from datetime import datetime
from decimal import Decimal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)


class GradeCreateSchemaMB(BaseModel):

    score: Decimal = Field(
        ge=0,
        max_digits=8,
        decimal_places=2,
    )

    feedback: str | None = Field(
        default=None,
        max_length=10000,
    )

    @field_validator("feedback")
    @classmethod
    def normalize_feedbackMB(
        cls,
        value: str | None,
    ) -> str | None:

        if value is None:
            return None

        normalized_value = value.strip()

        return normalized_value or None


class GradeUpdateSchemaMB(BaseModel):

    score: Decimal | None = Field(
        default=None,
        ge=0,
        max_digits=8,
        decimal_places=2,
    )

    feedback: str | None = Field(
        default=None,
        max_length=10000,
    )

    @field_validator("feedback")
    @classmethod
    def normalize_update_feedbackMB(
        cls,
        value: str | None,
    ) -> str | None:

        if value is None:
            return None

        normalized_value = value.strip()

        return normalized_value or None

    @model_validator(mode="after")
    def validate_grade_updateMB(self):

        if not self.model_fields_set:
            raise ValueError(
                "At least one field must be provided"
            )

        if (
            "score" in self.model_fields_set
            and self.score is None
        ):
            raise ValueError(
                "Score cannot be null"
            )

        return self


class GradeResponseSchemaMB(BaseModel):

    model_config = ConfigDict(
        from_attributes=True,
    )

    id: int
    submission_id: int
    graded_by: int
    score: Decimal
    feedback: str | None
    graded_at: datetime
    created_at: datetime
    updated_at: datetime


class StudentGradeSummarySchemaMB(BaseModel):

    course_id: int
    total_submissions: int
    graded_submissions: int
    average_score: Decimal | None
    grades: list[GradeResponseSchemaMB]
