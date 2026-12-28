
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
    """
    Create development users and their profiles.

    Existing users are preserved.
    Existing profiles are preserved.
    Username and email conflicts are validated
    before attempting to create new records.
    """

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

        usernameMB = user_dataMB["username"]
        emailMB = user_dataMB["email"]

        # Find an existing account using its email.
        existing_email_userMB = dbMB.scalar(
            select(UserModelMB).where(
                UserModelMB.email == emailMB
            )
        )

        # Find an existing account using its username.
        existing_username_userMB = dbMB.scalar(
            select(UserModelMB).where(
                UserModelMB.username == usernameMB
            )
        )

        # Prevent an email from being associated
        # with a different username.
        if (
            existing_email_userMB is not None
            and existing_email_userMB.username != usernameMB
        ):
            raise ValueError(
                "Seed email already belongs to a different username: "
                f"{emailMB}"
            )

        # Prevent a username from being associated
        # with a different email.
        if (
            existing_username_userMB is not None
            and existing_username_userMB.email != emailMB
        ):
            raise ValueError(
                "Seed username already belongs to a different email: "
                f"{usernameMB}"
            )

        # Prevent inconsistent records from being accepted
        # if email and username resolve to different users.
        if (
            existing_email_userMB is not None
            and existing_username_userMB is not None
            and existing_email_userMB.id
            != existing_username_userMB.id
        ):
            raise ValueError(
                "Seed email and username belong to different accounts: "
                f"{emailMB} / {usernameMB}"
            )

        # Create the user if it does not exist.
        userMB, user_createdMB = get_or_createMB(
            dbMB=dbMB,
            modelMB=UserModelMB,
            lookupMB={
                "email": emailMB,
            },
            valuesMB={
                "username": usernameMB,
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

        # Create the user's profile if it does not exist.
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
