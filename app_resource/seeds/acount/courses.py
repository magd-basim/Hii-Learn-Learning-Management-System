
from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import select

from app_resource.models.course import CourseModelMB
from app_resource.models.role import RoleModelMB
from app_resource.models.user import UserModelMB
from app_resource.models.user_role import UserRoleModelMB

from app_resource.seeds.context import SeedContextMB
from app_resource.seeds.helpers import get_or_createMB


SEED_COURSES_MB = [
    {
        "title": "Python Backend Development",
        "slug": "python-backend-development",
        "description": (
            "A practical introduction to Python backend development, "
            "API design, application structure, and database integration."
        ),
        "short_description": (
            "Build backend applications with Python and APIs."
        ),
        "level": "beginner",
        "language": "en",
        "price": Decimal("0.00"),
        "is_free": True,
        "instructor_username": "instructor.python",
    },
    {
        "title": "SQL and Database Fundamentals",
        "slug": "sql-database-fundamentals",
        "description": (
            "Learn relational database concepts, SQL queries, "
            "data modeling, and practical database operations."
        ),
        "short_description": (
            "Learn SQL queries and relational database fundamentals."
        ),
        "level": "beginner",
        "language": "en",
        "price": Decimal("0.00"),
        "is_free": True,
        "instructor_username": "instructor.sql",
    },
    {
        "title": "Modern Frontend Development",
        "slug": "modern-frontend-development",
        "description": (
            "Explore modern frontend development with component-based "
            "architecture, TypeScript, and practical UI development."
        ),
        "short_description": (
            "Learn modern frontend development and TypeScript."
        ),
        "level": "intermediate",
        "language": "en",
        "price": Decimal("0.00"),
        "is_free": True,
        "instructor_username": "instructor.frontend",
    },
]


def get_user_by_usernameMB(
    contextMB: SeedContextMB,
    usernameMB: str,
) -> UserModelMB:

    userMB = contextMB.dbMB.scalar(
        select(UserModelMB).where(
            UserModelMB.username == usernameMB
        )
    )

    if userMB is None:
        raise LookupError(
            f"Required seed user was not found: {usernameMB}"
        )

    return userMB


def assign_course_roleMB(
    contextMB: SeedContextMB,
    userMB: UserModelMB,
    role_codeMB: str,
    course_idMB: int,
    assigned_byMB: int,
) -> None:

    dbMB = contextMB.dbMB

    roleMB = dbMB.scalar(
        select(RoleModelMB).where(
            RoleModelMB.code == role_codeMB
        )
    )

    if roleMB is None:
        raise LookupError(
            f"Required role was not found: {role_codeMB}"
        )

    scope_keyMB = f"course:{course_idMB}"

    assignmentMB, createdMB = get_or_createMB(
        dbMB=dbMB,
        modelMB=UserRoleModelMB,
        lookupMB={
            "user_id": userMB.id,
            "role_id": roleMB.id,
            "scope_key": scope_keyMB,
        },
        valuesMB={
            "scope_type": "course",
            "scope_id": course_idMB,
            "assigned_by_user_id": assigned_byMB,
            "is_active": True,
        },
    )

    if createdMB:
        contextMB.record_createdMB("user_roles")
    else:
        contextMB.record_skippedMB("user_roles")


def seed_coursesMB(
    contextMB: SeedContextMB,
) -> None:

    dbMB = contextMB.dbMB

    super_adminMB = get_user_by_usernameMB(
        contextMB,
        "hii.superadmin",
    )

    assistantMB = get_user_by_usernameMB(
        contextMB,
        "assistant.learning",
    )

    student_aliMB = get_user_by_usernameMB(
        contextMB,
        "student.ali",
    )

    student_saraMB = get_user_by_usernameMB(
        contextMB,
        "student.sara",
    )

    for course_dataMB in SEED_COURSES_MB:

        instructorMB = get_user_by_usernameMB(
            contextMB,
            course_dataMB["instructor_username"],
        )

        courseMB, createdMB = get_or_createMB(
            dbMB=dbMB,
            modelMB=CourseModelMB,
            lookupMB={
                "slug": course_dataMB["slug"],
            },
            valuesMB={
                "title": course_dataMB["title"],
                "description": course_dataMB["description"],
                "short_description": course_dataMB[
                    "short_description"
                ],
                "thumbnail_url": None,
                "level": course_dataMB["level"],
                "language": course_dataMB["language"],
                "price": course_dataMB["price"],
                "is_free": course_dataMB["is_free"],
                "status": "published",
                "visibility": "public",
                "created_by": instructorMB.id,
                "published_at": datetime.now(timezone.utc),
            },
        )

        # Validate the existing course against the seed definition.
        if (
            courseMB.title != course_dataMB["title"]
            or courseMB.created_by != instructorMB.id
        ):
            raise ValueError(
                "Existing course does not match the seed definition: "
                f"{course_dataMB['slug']}"
            )

        if createdMB:
            contextMB.record_createdMB("courses")
        else:
            contextMB.record_skippedMB("courses")

        # Assign the instructor to the course.
        assign_course_roleMB(
            contextMB=contextMB,
            userMB=instructorMB,
            role_codeMB="instructor",
            course_idMB=courseMB.id,
            assigned_byMB=super_adminMB.id,
        )

        # Assign the assistant instructor to the course.
        assign_course_roleMB(
            contextMB=contextMB,
            userMB=assistantMB,
            role_codeMB="assistant_instructor",
            course_idMB=courseMB.id,
            assigned_byMB=super_adminMB.id,
        )

        # Assign students to the course.
        for studentMB in (
            student_aliMB,
            student_saraMB,
        ):

            assign_course_roleMB(
                contextMB=contextMB,
                userMB=studentMB,
                role_codeMB="student",
                course_idMB=courseMB.id,
                assigned_byMB=super_adminMB.id,
            )
