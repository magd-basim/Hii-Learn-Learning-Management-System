from datetime import datetime, timezone

from sqlalchemy import select

from app_resource.models.course import CourseModelMB
from app_resource.models.enrollment import EnrollmentModelMB
from app_resource.models.user import UserModelMB

from app_resource.seeds.context import SeedContextMB
from app_resource.seeds.helpers import get_or_createMB


SEED_STUDENT_USERNAMES_MB = (
    "student.ali",
    "student.sara",
)


def seed_enrollmentsMB(
    contextMB: SeedContextMB,
) -> None:

    dbMB = contextMB.dbMB

    coursesMB = dbMB.scalars(
        select(CourseModelMB).where(
            CourseModelMB.slug.in_([
                "python-backend-development",
                "sql-database-fundamentals",
                "modern-frontend-development",
            ])
        )
    ).all()

    if len(coursesMB) != 3:
        raise LookupError(
            "All three seed courses must exist before enrollment."
        )

    studentsMB = dbMB.scalars(
        select(UserModelMB).where(
            UserModelMB.username.in_(
                SEED_STUDENT_USERNAMES_MB
            )
        )
    ).all()

    if len(studentsMB) != 2:
        raise LookupError(
            "Both seed students must exist before enrollment."
        )

    for courseMB in coursesMB:

        if not courseMB.is_free or courseMB.price != 0:
            raise ValueError(
                "Seed enrollment expects a free course: "
                f"{courseMB.slug}"
            )

        for studentMB in studentsMB:

            nowMB = datetime.now(timezone.utc)

            enrollmentMB, createdMB = get_or_createMB(
                dbMB=dbMB,
                modelMB=EnrollmentModelMB,
                lookupMB={
                    "student_id": studentMB.id,
                    "course_id": courseMB.id,
                },
                valuesMB={
                    "status": "active",
                    "activated_at": nowMB,
                },
            )

            if enrollmentMB.status not in (
                "active",
                "completed",
            ):
                raise ValueError(
                    "Existing enrollment is not active. "
                    "Seed will not change its status: "
                    f"student={studentMB.username}, "
                    f"course={courseMB.slug}, "
                    f"status={enrollmentMB.status}"
                )

            if createdMB:
                contextMB.record_createdMB("enrollments")
            else:
                contextMB.record_skippedMB("enrollments")