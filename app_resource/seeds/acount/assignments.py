from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import select

from app_resource.models.assignment import AssignmentModelMB
from app_resource.models.course import CourseModelMB
from app_resource.models.course_content import (
    CourseSectionModelMB,
    LessonModelMB,
)
from app_resource.models.user import UserModelMB

from app_resource.seeds.context import SeedContextMB
from app_resource.seeds.helpers import get_or_createMB


SEED_ASSIGNMENTS_MB = {
    "python-backend-development": [
        {
            "title": "Python Fundamentals Exercise",
            "description": "Practice basic Python programming concepts.",
            "instructions": (
                "Write a Python program that accepts a list of numbers, "
                "calculates the sum and average, and handles an empty list "
                "without raising an error."
            ),
            "max_score": Decimal("100.00"),
            "lesson_position": 1,
        },
        {
            "title": "Backend API Design Exercise",
            "description": "Practice backend API design.",
            "instructions": (
                "Describe a REST API for managing courses. "
                "Include endpoints for listing, retrieving, creating, "
                "and updating courses. Explain the expected request "
                "and response data."
            ),
            "max_score": Decimal("100.00"),
            "lesson_position": 2,
        },
    ],
    "sql-database-fundamentals": [
        {
            "title": "Relational Database Exercise",
            "description": "Practice relational database design.",
            "instructions": (
                "Design two related tables for students and courses. "
                "Identify their primary keys and explain how a foreign "
                "key represents enrollment."
            ),
            "max_score": Decimal("100.00"),
            "lesson_position": 1,
        },
        {
            "title": "SQL Query Exercise",
            "description": "Practice SQL data retrieval.",
            "instructions": (
                "Write SQL queries using SELECT, WHERE, ORDER BY, "
                "and JOIN. Explain the purpose of each query."
            ),
            "max_score": Decimal("100.00"),
            "lesson_position": 2,
        },
    ],
    "modern-frontend-development": [
        {
            "title": "Frontend Foundations Exercise",
            "description": "Practice HTML, CSS, and JavaScript concepts.",
            "instructions": (
                "Explain the responsibility of HTML, CSS, and JavaScript "
                "in a browser-based application. Provide a small example "
                "of how they work together."
            ),
            "max_score": Decimal("100.00"),
            "lesson_position": 1,
        },
        {
            "title": "TypeScript Components Exercise",
            "description": "Practice typed component design.",
            "instructions": (
                "Create a TypeScript interface for a course card and "
                "describe the properties required by a reusable "
                "course component."
            ),
            "max_score": Decimal("100.00"),
            "lesson_position": 2,
        },
    ],
}


def get_course_lessonMB(
    contextMB: SeedContextMB,
    course_idMB: int,
    lesson_positionMB: int,
) -> LessonModelMB:

    dbMB = contextMB.dbMB

    sectionMB = dbMB.scalar(
        select(CourseSectionModelMB)
        .where(
            CourseSectionModelMB.course_id == course_idMB
        )
        .order_by(
            CourseSectionModelMB.position.asc()
        )
        .limit(1)
    )

    if sectionMB is None:
        raise LookupError(
            f"No section found for course {course_idMB}"
        )

    lessonMB = dbMB.scalar(
        select(LessonModelMB).where(
            LessonModelMB.section_id == sectionMB.id,
            LessonModelMB.position == lesson_positionMB,
        )
    )

    if lessonMB is None:
        raise LookupError(
            "Required assignment lesson was not found: "
            f"course={course_idMB}, "
            f"position={lesson_positionMB}"
        )

    return lessonMB


def seed_assignmentsMB(
    contextMB: SeedContextMB,
) -> None:

    dbMB = contextMB.dbMB

    for course_slugMB, assignmentsMB in (
        SEED_ASSIGNMENTS_MB.items()
    ):

        courseMB = dbMB.scalar(
            select(CourseModelMB).where(
                CourseModelMB.slug == course_slugMB
            )
        )

        if courseMB is None:
            raise LookupError(
                f"Seed course not found: {course_slugMB}"
            )

        instructorMB = dbMB.scalar(
            select(UserModelMB).where(
                UserModelMB.id == courseMB.created_by
            )
        )

        if instructorMB is None:
            raise LookupError(
                f"Course instructor not found: {course_slugMB}"
            )

        for assignment_dataMB in assignmentsMB:

            lessonMB = get_course_lessonMB(
                contextMB=contextMB,
                course_idMB=courseMB.id,
                lesson_positionMB=assignment_dataMB[
                    "lesson_position"
                ],
            )

            assignmentMB, createdMB = get_or_createMB(
                dbMB=dbMB,
                modelMB=AssignmentModelMB,
                lookupMB={
                    "course_id": courseMB.id,
                    "title": assignment_dataMB["title"],
                },
                valuesMB={
                    "lesson_id": lessonMB.id,
                    "created_by": instructorMB.id,
                    "description": assignment_dataMB["description"],
                    "instructions": assignment_dataMB["instructions"],
                    "max_score": assignment_dataMB["max_score"],
                    "due_date": (
                        datetime.now(timezone.utc)
                        + timedelta(days=30)
                    ),
                    "allow_late_submission": True,
                    "allow_resubmission": True,
                    "max_attempts": 2,
                    "status": "published",
                },
            )

            if (
                assignmentMB.lesson_id != lessonMB.id
                or assignmentMB.created_by != instructorMB.id
            ):
                raise ValueError(
                    "Existing assignment conflicts with seed data: "
                    f"{assignment_dataMB['title']}"
                )

            if createdMB:
                contextMB.record_createdMB("assignments")
            else:
                contextMB.record_skippedMB("assignments")