from datetime import datetime, timezone

from sqlalchemy import select

from app_resource.models.assignment import AssignmentModelMB
from app_resource.models.enrollment import EnrollmentModelMB
from app_resource.models.submission import SubmissionModelMB
from app_resource.models.user import UserModelMB

from app_resource.seeds.context import SeedContextMB
from app_resource.seeds.helpers import get_or_createMB


SEED_SUBMISSION_ANSWERS_MB = {
    "student.ali": (
        "I completed this exercise and documented the implementation "
        "steps, expected behavior, and relevant edge cases."
    ),
    "student.sara": (
        "This is my submitted solution. I reviewed the requirements "
        "and included an explanation of the approach and its results."
    ),
}


def seed_submissionsMB(
    contextMB: SeedContextMB,
) -> None:

    dbMB = contextMB.dbMB

    studentsMB = dbMB.scalars(
        select(UserModelMB).where(
            UserModelMB.username.in_(
                list(SEED_SUBMISSION_ANSWERS_MB.keys())
            )
        )
    ).all()

    assignmentsMB = dbMB.scalars(
        select(AssignmentModelMB).where(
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

    if len(studentsMB) != 2:
        raise LookupError(
            "Seed students are missing."
        )

    if len(assignmentsMB) != 6:
        raise LookupError(
            "All six seed assignments must exist."
        )

    for assignmentMB in assignmentsMB:

        for studentMB in studentsMB:

            enrollmentMB = dbMB.scalar(
                select(EnrollmentModelMB).where(
                    EnrollmentModelMB.student_id == studentMB.id,
                    EnrollmentModelMB.course_id == assignmentMB.course_id,
                )
            )

            if enrollmentMB is None or enrollmentMB.status not in (
                "active",
                "completed",
            ):
                raise ValueError(
                    "Student must have an active enrollment "
                    "before submitting an assignment."
                )

            submissionMB, createdMB = get_or_createMB(
                dbMB=dbMB,
                modelMB=SubmissionModelMB,
                lookupMB={
                    "assignment_id": assignmentMB.id,
                    "student_id": studentMB.id,
                    "attempt_number": 1,
                },
                valuesMB={
                    "text_answer": (
                        SEED_SUBMISSION_ANSWERS_MB[
                            studentMB.username
                        ]
                    ),
                    "submitted_at": datetime.now(timezone.utc),
                    "is_late": False,
                    "status": "graded",
                },
            )

            if createdMB:
                contextMB.record_createdMB("submissions")
            else:
                contextMB.record_skippedMB("submissions")