
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class LessonProgressResponseSchemaMB(BaseModel):

    model_config = ConfigDict(
        from_attributes=True,
    )

    id: int
    student_id: int
    lesson_id: int
    course_id: int
    is_completed: bool
    completed_at: datetime | None
    last_accessed_at: datetime | None
    created_at: datetime
    updated_at: datetime


class CourseProgressResponseSchemaMB(BaseModel):

    course_id: int
    course_title: str
    total_lessons: int
    completed_lessons: int
    progress_percentage: Decimal
    last_accessed_lesson_id: int | None
    last_accessed_lesson_title: str | None
    last_accessed_at: datetime | None
    lesson_progress: list[LessonProgressResponseSchemaMB] = Field(
        default_factory=list
    )


class LessonCompletionSchemaMB(BaseModel):

    is_completed: bool = True


class StudentProgressSummarySchemaMB(BaseModel):

    student_id: int
    username: str
    email: str
    total_lessons: int
    completed_lessons: int
    progress_percentage: Decimal
    last_accessed_at: datetime | None
