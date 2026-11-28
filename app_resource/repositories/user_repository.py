from sqlalchemy import select
from sqlalchemy.orm import Session

from app_resource.models.user import UserModelMB
from app_resource.models.user_profile import UserProfileModelMB


class UserRepositoryMB:

    def __init__(self, db: Session):
        self.db = db

    def create_userMB(self, user_data: dict):

        user = UserModelMB(**user_data)

        self.db.add(user)
        self.db.flush()
        self.db.refresh(user)

        return user

    def get_user_by_idMB(self, user_id: int):

        statement = select(UserModelMB).where(
            UserModelMB.id == user_id
        )

        return self.db.scalar(statement)

    def get_user_by_emailMB(self, email: str):

        statement = select(UserModelMB).where(
            UserModelMB.email == email
        )

        return self.db.scalar(statement)

    def get_user_by_usernameMB(self, username: str):

        statement = select(UserModelMB).where(
            UserModelMB.username == username
        )

        return self.db.scalar(statement)

    def update_userMB(self, user, update_data: dict):

        for field, value in update_data.items():
            setattr(user, field, value)

        self.db.flush()
        self.db.refresh(user)

        return user

    def update_user_passwordMB(self, user, hashed_password: str):

        user.hashed_password = hashed_password

        self.db.flush()

        return user

    def update_user_verification_statusMB(self, user, status: bool):

        user.is_verified = status

        self.db.flush()

        return user

    def update_user_lock_statusMB(self, user, status: bool):

        user.is_locked = status

        self.db.flush()

        return user

    def update_failed_login_attemptsMB(self, user, attempts: int):

        user.failed_login_attempts = attempts

        self.db.flush()

        return user

    def get_user_profileMB(self, user_id: int):

        statement = select(UserProfileModelMB).where(
            UserProfileModelMB.user_id == user_id
        )

        return self.db.scalar(statement)

    def create_user_profileMB(self, user_id: int, profile_data: dict):

        profile = UserProfileModelMB(
            user_id=user_id,
            **profile_data
        )

        self.db.add(profile)
        self.db.flush()
        self.db.refresh(profile)

        return profile

    def update_user_profileMB(self, profile, update_data: dict):

        for field, value in update_data.items():
            setattr(profile, field, value)

        self.db.flush()
        self.db.refresh(profile)

        return profile

    def delete_userMB(self, user):

        self.db.delete(user)
        self.db.flush()
