from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import select

from app_resource.models.assignment import AssignmentModelMB
from app_resource.models.course import CourseModelMB
from app_resource.models.course_content import (
    CourseSectionModelMB,
    LessonModelMB,
)
from app_resource.models.grade import GradeModelMB
from app_resource.models.learning_progress import LessonProgressModelMB
from app_resource.models.submission import SubmissionModelMB
from app_resource.models.user import UserModelMB

from app_resource.seeds.context import SeedContextMB
from app_resource.seeds.helpers import get_or_createMB


def seed_gradesMB(
    contextMB: SeedContextMB,
) -> None:

    dbMB = contextMB.dbMB

    submissionsMB = dbMB.scalars(
        select(SubmissionModelMB)
        .join(
            AssignmentModelMB,
            AssignmentModelMB.id == SubmissionModelMB.assignment_id,
        )
        .where(
            AssignmentModelMB.title.in_([
                "Python Fundamentals Exercise",
                "Backend API Design Exercise",
                "Relational Database Exercise",
                "SQL Query Exercise",
                "Frontend Foundations Exercise",
                "TypeScript Components Exercise",
            ])
        )
    ).all()

    if len(submissionsMB) != 12:
        raise LookupError(
            "Expected twelve seed submissions before grading."
        )

    for submissionMB in submissionsMB:

        assignmentMB = dbMB.get(
            AssignmentModelMB,
            submissionMB.assignment_id,
        )

        if assignmentMB is None:
            raise LookupError(
                "Submission assignment was not found."
            )

        scoreMB = (
            assignmentMB.max_score
            * Decimal("0.85")
        )

        gradeMB, createdMB = get_or_createMB(
            dbMB=dbMB,
            modelMB=GradeModelMB,
            lookupMB={
                "submission_id": submissionMB.id,
            },
            valuesMB={
                "graded_by": assignmentMB.created_by,
                "score": scoreMB,
                "feedback": (
                    "Good work. The submission demonstrates "
                    "a clear understanding of the assignment."
                ),
                "graded_at": datetime.now(timezone.utc),
            },
        )

        if gradeMB.score > assignmentMB.max_score:
            raise ValueError(
                "Existing grade exceeds assignment maximum score."
            )

        if createdMB:
            contextMB.record_createdMB("grades")
        else:
            contextMB.record_skippedMB("grades")


def seed_learning_progressMB(
    contextMB: SeedContextMB,
) -> None:

    dbMB = contextMB.dbMB

    studentsMB = dbMB.scalars(
        select(UserModelMB).where(
            UserModelMB.username.in_([
                "student.ali",
                "student.sara",
            ])
        )
    ).all()

    coursesMB = dbMB.scalars(
        select(CourseModelMB).where(
            CourseModelMB.slug.in_([
                "python-backend-development",
                "sql-database-fundamentals",
                "modern-frontend-development",
            ])
        )
    ).all()

    for courseMB in coursesMB:

        sectionsMB = dbMB.scalars(
            select(CourseSectionModelMB)
            .where(
                CourseSectionModelMB.course_id == courseMB.id
            )
            .order_by(
                CourseSectionModelMB.position.asc()
            )
        ).all()

        lessonsMB = []

        for sectionMB in sectionsMB:

            section_lessonsMB = dbMB.scalars(
                select(LessonModelMB)
                .where(
                    LessonModelMB.section_id == sectionMB.id,
                    LessonModelMB.is_published.is_(True),
                )
                .order_by(
                    LessonModelMB.position.asc()
                )
            ).all()

            lessonsMB.extend(section_lessonsMB)

        for studentMB in studentsMB:

            for lesson_indexMB, lessonMB in enumerate(
                lessonsMB
            ):

                is_completedMB = (
                    studentMB.username == "student.ali"
                    or lesson_indexMB == 0
                )

                nowMB = datetime.now(timezone.utc)

                progressMB, createdMB = get_or_createMB(
                    dbMB=dbMB,
                    modelMB=LessonProgressModelMB,
                    lookupMB={
                        "student_id": studentMB.id,
                        "lesson_id": lessonMB.id,
                    },
                    valuesMB={
                        "course_id": courseMB.id,
                        "is_completed": is_completedMB,
                        "completed_at": (
                            nowMB if is_completedMB else None
                        ),
                        "last_accessed_at": nowMB,
                    },
                )

                if progressMB.course_id != courseMB.id:
                    raise ValueError(
                        "Existing lesson progress has a different course."
                    )

                if createdMB:
                    contextMB.record_createdMB("lesson_progress")
                else:
                    contextMB.record_skippedMB("lesson_progress")


def seed_grades_and_progressMB(
    contextMB: SeedContextMB,
) -> None:

    seed_gradesMB(contextMB)

    seed_learning_progressMB(contextMB)