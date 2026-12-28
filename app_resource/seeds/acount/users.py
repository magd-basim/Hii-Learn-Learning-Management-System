import os

from dotenv import load_dotenv
from sqlalchemy import select

from app_resource.core.security import hash_passwordMB
from app_resource.models.user import UserModelMB
from app_resource.models.user_profile import UserProfileModelMB
from app_resource.seeds.context import SeedContextMB
from app_resource.seeds.helpers import get_or_createMB


SEED_USERS_MB = [
    {
        "username": "hii.superadmin",
        "email": "superadmin@hii-learn.local",
        "first_name": "System",
        "last_name": "Owner",
        "bio": "Synthetic development super administrator account.",
        "system_role": "super_admin",
    },
    {
        "username": "hii.admin",
        "email": "admin@hii-learn.local",
        "first_name": "Platform",
        "last_name": "Administrator",
        "bio": "Synthetic development administrator account.",
        "system_role": "admin",
    },
    {
        "username": "instructor.python",
        "email": "python.instructor@hii-learn.local",
        "first_name": "Alex",
        "last_name": "Morgan",
        "bio": "Instructor account for Python and backend development courses.",
        "system_role": None,
    },
    {
        "username": "instructor.sql",
        "email": "sql.instructor@hii-learn.local",
        "first_name": "Sam",
        "last_name": "Taylor",
        "bio": "Instructor account for database and SQL courses.",
        "system_role": None,
    },
    {
        "username": "instructor.frontend",
        "email": "frontend.instructor@hii-learn.local",
        "first_name": "Jordan",
        "last_name": "Lee",
        "bio": "Instructor account for frontend development courses.",
        "system_role": None,
    },
    {
        "username": "assistant.learning",
        "email": "assistant@hii-learn.local",
        "first_name": "Casey",
        "last_name": "Reed",
        "bio": "Synthetic assistant instructor account.",
        "system_role": None,
    },
    {
        "username": "student.ali",
        "email": "ali.student@hii-learn.local",
        "first_name": "Ali",
        "last_name": "Hassan",
        "bio": "Synthetic student account for development data.",
        "system_role": None,
    },
    {
        "username": "student.sara",
        "email": "sara.student@hii-learn.local",
        "first_name": "Sara",
        "last_name": "Khalid",
        "bio": "Synthetic student account for development data.",
        "system_role": None,
    },
]


def seed_usersMB(
    contextMB: SeedContextMB,
) -> None:

    load_dotenv()

    seed_passwordMB = os.getenv(
        "HII_LEARN_SEED_PASSWORD",
        "",
    )

    if len(seed_passwordMB) < 12:

        raise RuntimeError(
            "HII_LEARN_SEED_PASSWORD must be configured "
            "with at least 12 characters before creating "
            "development seed users."
        )

    dbMB = contextMB.dbMB

    password_hashMB = hash_passwordMB(
        seed_passwordMB
    )

    for user_dataMB in SEED_USERS_MB:
        if userMB.username != user_dataMB["username"]:

            raise ValueError(
              "Seed email already belongs to a different username: "
                f"{user_dataMB['email']}"
    )

        userMB, user_createdMB = get_or_createMB(
            dbMB=dbMB,
            modelMB=UserModelMB,
            lookupMB={
                "email": user_dataMB["email"],
            },
            valuesMB={
                "username": user_dataMB["username"],
                "hashed_password": password_hashMB,
                "first_name": user_dataMB["first_name"],
                "last_name": user_dataMB["last_name"],
                "is_active": True,
                "is_verified": True,
                "is_locked": False,
                "failed_login_attempts": 0,
            },
        )

        if user_createdMB:
            contextMB.record_createdMB("users")
        else:
            contextMB.record_skippedMB("users")

        existing_usernameMB = dbMB.scalar(
            select(UserModelMB).where(
                UserModelMB.username
                == user_dataMB["username"]
            )
        )

        if user_createdMB:

          load_dotenv()

          seed_passwordMB = os.getenv(
           "HII_LEARN_SEED_PASSWORD",
              "",
    )

        if len(seed_passwordMB) < 12:

          raise RuntimeError(
            "HII_LEARN_SEED_PASSWORD must contain "
            "at least 12 characters."
         )

        password_hashMB = hash_passwordMB(
        seed_passwordMB
    )
        if (
            existing_usernameMB is not None
            and existing_usernameMB.id != userMB.id
        ):

            raise ValueError(
                "Seed username conflicts with another account: "
                f"{user_dataMB['username']}"
            )

        profileMB, profile_createdMB = get_or_createMB(
            dbMB=dbMB,
            modelMB=UserProfileModelMB,
            lookupMB={
                "user_id": userMB.id,
            },
            valuesMB={
                "bio": user_dataMB["bio"],
                "profile_picture": None,
                "phone_number": None,
                "date_of_birth": None,
            },
        )

        if profile_createdMB:
            contextMB.record_createdMB("user_profiles")
        else:
            contextMB.record_skippedMB("user_profiles")