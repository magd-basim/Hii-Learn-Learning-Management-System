from sqlalchemy.orm import Session

from app_resource.repositories.user_repository import UserRepositoryMB
from app_resource.core.exceptions import (
    UserAlreadyExistsErrorMB,
    UserNotFoundErrorMB,
)
from app_resource.schemas.user import UserCreateSchemaMB
from app_resource.schemas.user_profile import UserProfileUpdateSchemaMB


class UserServiceMB:
    def __init__(self, db: Session):
        self.db = db
        self.user_repository = UserRepositoryMB(db)

    def create_user_accountMB(self, user_data: UserCreateSchemaMB):
        if self.user_repository.get_user_by_emailMB(user_data.email):
            raise UserAlreadyExistsErrorMB("Email already exists")

        if self.user_repository.get_user_by_usernameMB(user_data.username):
            raise UserAlreadyExistsErrorMB("Username already exists")

        try:
            user = self.user_repository.create_userMB(
                user_data.model_dump()
            )

            self.db.commit()
            self.db.refresh(user)

            return user

        except Exception:
            self.db.rollback()
            raise

    def get_user_detailsMB(self, user_id: int):
        user = self.user_repository.get_user_by_idMB(user_id)

        if not user:
            raise UserNotFoundErrorMB("User not found")

        return user

    def update_user_profileMB(
        self,
        user_id: int,
        profile_data: UserProfileUpdateSchemaMB
    ):
        user = self.get_user_detailsMB(user_id)

        try:
            profile = self.user_repository.get_user_profileMB(user_id)

            update_data = profile_data.model_dump(exclude_unset=True)

            if profile:
                profile = self.user_repository.update_user_profileMB(
                    profile,
                    update_data
                )
            else:
                profile = self.user_repository.create_user_profileMB(
                    user_id,
                    update_data
                )

            self.db.commit()
            self.db.refresh(profile)

            return profile

        except Exception:
            self.db.rollback()
            raise

    def deactivate_user_accountMB(self, user_id: int):
        user = self.get_user_detailsMB(user_id)

        try:
            user.is_active = False

            self.db.commit()
            self.db.refresh(user)

            return user

        except Exception:
            self.db.rollback()
            raise

    def activate_user_accountMB(self, user_id: int):
        user = self.get_user_detailsMB(user_id)

        try:
            user.is_active = True

            self.db.commit()
            self.db.refresh(user)

            return user

        except Exception:
            self.db.rollback()
            raise

    def update_user_detailsMB(self, user_id: int, update_data):
        user = self.get_user_detailsMB(user_id)

        data = update_data.model_dump(
         exclude_unset=True,
         exclude_none=True
        )
        if "email" in data:
            existing = self.user_repository.get_user_by_emailMB(data["email"])
            if existing and existing.id != user_id:
                raise UserAlreadyExistsErrorMB("Email already exists")

        if "username" in data:
            existing = self.user_repository.get_user_by_usernameMB(data["username"])
            if existing and existing.id != user_id:
                raise UserAlreadyExistsErrorMB("Username already exists")

        try:
            user = self.user_repository.update_userMB(user, data)

            self.db.commit()
            self.db.refresh(user)

            return user

        except Exception:
            self.db.rollback()
            raise