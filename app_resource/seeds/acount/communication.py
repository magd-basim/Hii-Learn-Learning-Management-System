
from datetime import datetime, timezone

from sqlalchemy import select

from app_resource.models.course import CourseModelMB
from app_resource.models.course_communication import (
    AnnouncementModelMB,
    DiscussionReplyModelMB,
    DiscussionThreadModelMB,
)
from app_resource.models.course_content import (
    CourseSectionModelMB,
    LessonModelMB,
)
from app_resource.models.user import UserModelMB

from app_resource.seeds.context import SeedContextMB
from app_resource.seeds.helpers import get_or_createMB


SEED_ANNOUNCEMENTS_MB = {
    "python-backend-development": {
        "title": "Welcome to Python Backend Development",
        "content": (
            "Welcome to the course. Start with the introductory lessons, "
            "review the course materials, and submit the exercises "
            "before their due dates."
        ),
    },
    "sql-database-fundamentals": {
        "title": "Welcome to SQL and Database Fundamentals",
        "content": (
            "Welcome to the database course. Follow the lessons in order, "
            "practice the SQL examples, and use the discussion area "
            "when you need clarification."
        ),
    },
    "modern-frontend-development": {
        "title": "Welcome to Modern Frontend Development",
        "content": (
            "Welcome to the frontend course. Review the foundations, "
            "practice the examples, and complete the TypeScript exercise."
        ),
    },
}


SEED_DISCUSSIONS_MB = {
    "python-backend-development": {
        "title": "How should I structure a Python backend project?",
        "content": (
            "I would like to understand how API, service, repository, "
            "and model layers work together in a maintainable backend."
        ),
        "replies": [
            (
                "Start by separating HTTP handling from business logic. "
                "Keep database access in the repository layer."
            ),
            (
                "Also keep each service focused on a clear use case "
                "and avoid putting all logic in the route handlers."
            ),
        ],
    },
    "sql-database-fundamentals": {
        "title": "When should I use a foreign key?",
        "content": (
            "What is the practical purpose of a foreign key, "
            "and how does it help maintain relational data integrity?"
        ),
        "replies": [
            (
                "A foreign key ensures that a referenced record exists "
                "and helps preserve relationships between tables."
            ),
            (
                "It is especially useful for relationships such as "
                "students and their course enrollments."
            ),
        ],
    },
    "modern-frontend-development": {
        "title": "Why use TypeScript with React?",
        "content": (
            "I would like to understand how TypeScript improves "
            "component development and application maintainability."
        ),
        "replies": [
            (
                "TypeScript helps define component props and data shapes "
                "so many mistakes can be caught during development."
            ),
            (
                "It also improves editor autocomplete and makes "
                "refactoring larger applications safer."
            ),
        ],
    },
}


def get_first_course_lessonMB(
    contextMB: SeedContextMB,
    course_idMB: int,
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
        select(LessonModelMB)
        .where(
            LessonModelMB.section_id == sectionMB.id
        )
        .order_by(
            LessonModelMB.position.asc()
        )
        .limit(1)
    )

    if lessonMB is None:
        raise LookupError(
            f"No lesson found for course {course_idMB}"
        )

    return lessonMB


def seed_announcementsMB(
    contextMB: SeedContextMB,
) -> None:

    dbMB = contextMB.dbMB

    coursesMB = dbMB.scalars(
        select(CourseModelMB).where(
            CourseModelMB.slug.in_(
                list(SEED_ANNOUNCEMENTS_MB.keys())
            )
        )
    ).all()

    for courseMB in coursesMB:

        announcement_dataMB = SEED_ANNOUNCEMENTS_MB[
            courseMB.slug
        ]

        announcementMB, createdMB = get_or_createMB(
            dbMB=dbMB,
            modelMB=AnnouncementModelMB,
            lookupMB={
                "course_id": courseMB.id,
                "title": announcement_dataMB["title"],
            },
            valuesMB={
                "created_by": courseMB.created_by,
                "content": announcement_dataMB["content"],
                "is_published": True,
                "published_at": datetime.now(timezone.utc),
            },
        )

        if announcementMB.created_by != courseMB.created_by:
            raise ValueError(
                "Existing announcement creator conflicts "
                "with course owner."
            )

        if createdMB:
            contextMB.record_createdMB("announcements")
        else:
            contextMB.record_skippedMB("announcements")


def seed_discussionsMB(
    contextMB: SeedContextMB,
) -> None:

    dbMB = contextMB.dbMB

    coursesMB = dbMB.scalars(
        select(CourseModelMB).where(
            CourseModelMB.slug.in_(
                list(SEED_DISCUSSIONS_MB.keys())
            )
        )
    ).all()

    studentsMB = dbMB.scalars(
        select(UserModelMB).where(
            UserModelMB.username.in_([
                "student.ali",
                "student.sara",
            ])
        )
    ).all()

    # Stable ordering ensures deterministic reply authors.
    studentsMB = sorted(
        studentsMB,
        key=lambda studentMB: studentMB.username,
    )

    if len(studentsMB) != 2:
        raise LookupError(
            "Seed students are required for discussion replies."
        )

    for courseMB in coursesMB:

        discussion_dataMB = SEED_DISCUSSIONS_MB[
            courseMB.slug
        ]

        lessonMB = get_first_course_lessonMB(
            contextMB,
            courseMB.id,
        )

        threadMB, thread_createdMB = get_or_createMB(
            dbMB=dbMB,
            modelMB=DiscussionThreadModelMB,
            lookupMB={
                "course_id": courseMB.id,
                "title": discussion_dataMB["title"],
            },
            valuesMB={
                "lesson_id": lessonMB.id,
                "created_by": studentsMB[0].id,
                "content": discussion_dataMB["content"],
                "status": "open",
            },
        )

        if thread_createdMB:
            contextMB.record_createdMB("discussion_threads")
        else:
            contextMB.record_skippedMB("discussion_threads")

        for reply_indexMB, reply_contentMB in enumerate(
            discussion_dataMB["replies"]
        ):

            reply_authorMB = studentsMB[
                reply_indexMB % len(studentsMB)
            ]

            replyMB, reply_createdMB = get_or_createMB(
                dbMB=dbMB,
                modelMB=DiscussionReplyModelMB,
                lookupMB={
                    "thread_id": threadMB.id,
                    "created_by": reply_authorMB.id,
                    "content": reply_contentMB,
                },
                valuesMB={
                    "parent_reply_id": None,
                },
            )

            if reply_createdMB:
                contextMB.record_createdMB("discussion_replies")
            else:
                contextMB.record_skippedMB("discussion_replies")


def seed_communicationMB(
    contextMB: SeedContextMB,
) -> None:

    seed_announcementsMB(contextMB)

    seed_discussionsMB(contextMB)
