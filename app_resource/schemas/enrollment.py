
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


EnrollmentStatus = Literal[
    "pending",
    "active",
    "completed",
    "cancelled",
]


class EnrollmentCreateSchemaMB(BaseModel):
    pass


class EnrollmentStatusUpdateSchemaMB(BaseModel):

    status: Literal[
        "active",
        "cancelled",
    ]


class EnrollmentResponseSchemaMB(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    student_id: int
    course_id: int
    status: EnrollmentStatus
    enrolled_at: datetime
    activated_at: datetime | None
    completed_at: datetime | None
    cancelled_at: datetime | None
    created_at: datetime
    updated_at: datetime


class EnrollmentStudentResponseSchemaMB(BaseModel):

    enrollment_id: int
    student_id: int
    username: str
    email: str
    first_name: str
    last_name: str
    status: EnrollmentStatus
    enrolled_at: datetime
    activated_at: datetime | None


class EnrollmentListResponseSchemaMB(BaseModel):

    items: list[EnrollmentResponseSchemaMB]
    total: int
    page: int
    page_size: int
    pages: int


class CourseEnrollmentStatisticsSchemaMB(BaseModel):

    course_id: int
    total: int
    pending: int
    active: int
    completed: int
    cancelled: int
