
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


CertificateStatus = Literal[
    "active",
    "revoked",
]


class CertificateResponseSchemaMB(BaseModel):

    model_config = ConfigDict(
        from_attributes=True,
    )

    id: int
    student_id: int
    course_id: int
    enrollment_id: int
    certificate_number: str
    verification_code: str
    issued_at: datetime
    certificate_file_url: str
    status: CertificateStatus
    revoked_at: datetime | None
    revocation_reason: str | None
    created_at: datetime


class CertificateVerificationResponseSchemaMB(BaseModel):

    is_valid: bool
    certificate_number: str | None
    course_title: str | None
    student_name: str | None
    issued_at: datetime | None
    status: CertificateStatus | None


class CertificateRevocationSchemaMB(BaseModel):

    reason: str | None = Field(
        default=None,
        max_length=1000,
    )

    @field_validator("reason")
    @classmethod
    def normalize_revocation_reasonMB(
        cls,
        value: str | None,
    ) -> str | None:

        if value is None:
            return None

        normalized_value = value.strip()

        return normalized_value or None
