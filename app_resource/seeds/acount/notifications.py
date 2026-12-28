
from sqlalchemy import select

from app_resource.models.assignment import AssignmentModelMB
from app_resource.models.course import CourseModelMB
from app_resource.models.course_communication import (
    AnnouncementModelMB,
)
from app_resource.models.enrollment import EnrollmentModelMB
from app_resource.models.notification import NotificationModelMB

from app_resource.seeds.context import SeedContextMB
from app_resource.seeds.helpers import get_or_createMB


def create_notificationMB(
    contextMB: SeedContextMB,
    user_idMB: int,
    titleMB: str,
    messageMB: str,
    notification_typeMB: str,
    event_keyMB: str,
    related_resource_typeMB: str | None = None,
    related_resource_idMB: int | None = None,
) -> None:

    notificationMB, createdMB = get_or_createMB(
        dbMB=contextMB.dbMB,
        modelMB=NotificationModelMB,
        lookupMB={
            "user_id": user_idMB,
            "event_key": event_keyMB,
        },
        valuesMB={
            "title": titleMB,
            "message": messageMB,
            "notification_type": notification_typeMB,
            "related_resource_type": related_resource_typeMB,
            "related_resource_id": related_resource_idMB,
            "is_read": False,
            "read_at": None,
        },
    )

    if (
        notificationMB.notification_type
        != notification_typeMB
    ):
        raise ValueError(
            "Existing notification event key has a different type: "
            f"{event_keyMB}"
        )

    if createdMB:
        contextMB.record_createdMB("notifications")
    else:
        contextMB.record_skippedMB("notifications")


def seed_enrollment_notificationsMB(
    contextMB: SeedContextMB,
) -> None:

    dbMB = contextMB.dbMB

    enrollmentsMB = dbMB.scalars(
        select(EnrollmentModelMB)
        .join(
            CourseModelMB,
            CourseModelMB.id == EnrollmentModelMB.course_id,
        )
        .where(
            CourseModelMB.slug.in_([
                "python-backend-development",
                "sql-database-fundamentals",
                "modern-frontend-development",
            ]),
            EnrollmentModelMB.status.in_([
                "active",
                "completed",
            ]),
        )
    ).all()

    for enrollmentMB in enrollmentsMB:

        courseMB = dbMB.get(
            CourseModelMB,
            enrollmentMB.course_id,
        )

        if courseMB is None:
            continue

        create_notificationMB(
            contextMB=contextMB,
            user_idMB=enrollmentMB.student_id,
            titleMB="Enrollment confirmed",
            messageMB=(
                f"Your enrollment in {courseMB.title} is active. "
                "You can now access the course lessons."
            ),
            notification_typeMB="enrollment_confirmation",
            event_keyMB=(
                f"seed:enrollment:{enrollmentMB.id}:confirmed"
            ),
            related_resource_typeMB="enrollment",
            related_resource_idMB=enrollmentMB.id,
        )


def seed_announcement_notificationsMB(
    contextMB: SeedContextMB,
) -> None:

    dbMB = contextMB.dbMB

    announcementsMB = dbMB.scalars(
        select(AnnouncementModelMB).where(
            AnnouncementModelMB.is_published.is_(True),
            AnnouncementModelMB.title.in_([
                "Welcome to Python Backend Development",
                "Welcome to SQL and Database Fundamentals",
                "Welcome to Modern Frontend Development",
            ]),
        )
    ).all()

    for announcementMB in announcementsMB:

        courseMB = dbMB.get(
            CourseModelMB,
            announcementMB.course_id,
        )

        if courseMB is None:
            continue

        enrollmentsMB = dbMB.scalars(
            select(EnrollmentModelMB).where(
                EnrollmentModelMB.course_id == courseMB.id,
                EnrollmentModelMB.status.in_([
                    "active",
                    "completed",
                ]),
            )
        ).all()

        for enrollmentMB in enrollmentsMB:

            create_notificationMB(
                contextMB=contextMB,
                user_idMB=enrollmentMB.student_id,
                titleMB=announcementMB.title,
                messageMB=(
                    f"New course announcement: "
                    f"{announcementMB.title}"
                ),
                notification_typeMB="course_announcement",
                event_keyMB=(
                    f"seed:announcement:{announcementMB.id}:"
                    f"user:{enrollmentMB.student_id}"
                ),
                related_resource_typeMB="announcement",
                related_resource_idMB=announcementMB.id,
            )


def seed_assignment_notificationsMB(
    contextMB: SeedContextMB,
) -> None:

    dbMB = contextMB.dbMB

    assignmentsMB = dbMB.scalars(
        select(AssignmentModelMB).where(
            AssignmentModelMB.title.in_([
                "Python Fundamentals Exercise",
                "Backend API Design Exercise",
                "Relational Database Exercise",
                "SQL Query Exercise",
                "Frontend Foundations Exercise",
                "TypeScript Components Exercise",
            ]),
            AssignmentModelMB.status == "published",
        )
    ).all()

    for assignmentMB in assignmentsMB:

        enrollmentsMB = dbMB.scalars(
            select(EnrollmentModelMB).where(
                EnrollmentModelMB.course_id == assignmentMB.course_id,
                EnrollmentModelMB.status.in_([
                    "active",
                    "completed",
                ]),
            )
        ).all()

        for enrollmentMB in enrollmentsMB:

            create_notificationMB(
                contextMB=contextMB,
                user_idMB=enrollmentMB.student_id,
                titleMB="New assignment published",
                messageMB=(
                    f"A new assignment is available: "
                    f"{assignmentMB.title}"
                ),
                notification_typeMB="assignment_published",
                event_keyMB=(
                    f"seed:assignment:{assignmentMB.id}:"
                    f"user:{enrollmentMB.student_id}"
                ),
                related_resource_typeMB="assignment",
                related_resource_idMB=assignmentMB.id,
            )


def seed_notificationsMB(
    contextMB: SeedContextMB,
) -> None:

    seed_enrollment_notificationsMB(contextMB)

    seed_announcement_notificationsMB(contextMB)

    seed_assignment_notificationsMB(contextMB)
