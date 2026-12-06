from datetime import datetime, timezone

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app_resource.core.exceptions import (
    UserAlreadyExistsErrorMB,
    UserNotFoundErrorMB,
)
from app_resource.models.user import UserModelMB
from app_resource.repositories.permission_repository import (
    PermissionRepositoryMB,
)
from app_resource.repositories.user_permission_repository import (
    UserPermissionRepositoryMB,
)


class UserPermissionServiceMB:

    VALID_SCOPE_TYPES = ("system", "course")

    def __init__(self, db: Session):
        self.db = db
        self.user_permission_repository = UserPermissionRepositoryMB(db)
        self.permission_repository = PermissionRepositoryMB(db)

    @staticmethod
    def normalize_datetimeMB(
        value: datetime | None,
    ) -> datetime | None:

        if value is None:
            return None

        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)

        return value.astimezone(timezone.utc)

    def validate_scopeMB(
        self,
        scope_type: str,
        scope_id: int | None,
    ):

        if scope_type not in self.VALID_SCOPE_TYPES:
            raise ValueError("Invalid permission scope")

        if scope_type == "system" and scope_id is not None:
            raise ValueError(
                "System permission cannot have scope ID"
            )

        if scope_type == "course" and (
            scope_id is None or scope_id <= 0
        ):
            raise ValueError(
                "Course permission requires a valid course ID"
            )

    def grant_permission_to_userMB(
        self,
        user_id: int,
        permission_id: int,
        scope_type: str,
        scope_id: int | None = None,
        granted_by: int | None = None,
        expires_at: datetime | None = None,
        grant_reason: str | None = None,
    ):

        user = self.db.get(UserModelMB, user_id)

        if not user:
            raise UserNotFoundErrorMB("User not found")

        if not user.is_active:
            raise ValueError(
                "Cannot grant permission to inactive user"
            )

        self.validate_scopeMB(
            scope_type=scope_type,
            scope_id=scope_id,
        )

        permission = self.permission_repository.get_permission_by_idMB(
            permission_id
        )

        if not permission or not permission.is_active:
            raise UserNotFoundErrorMB(
                "Active permission not found"
            )

        normalized_expiry = self.normalize_datetimeMB(
            expires_at
        )

        current_time = datetime.now(timezone.utc)

        if (
            normalized_expiry is not None
            and normalized_expiry <= current_time
        ):
            raise ValueError(
                "Permission expiry must be in the future"
            )

        if granted_by is not None:

            grantor = self.db.get(
                UserModelMB,
                granted_by,
            )

            if not grantor or not grantor.is_active:
                raise UserNotFoundErrorMB(
                    "Granting user not found or inactive"
                )

        scope_key = (
            "system"
            if scope_type == "system"
            else f"course:{scope_id}"
        )

        existing = self.user_permission_repository.get_user_permissionMB(
            user_id=user_id,
            permission_id=permission_id,
            scope_key=scope_key,
        )

        if existing and existing.is_active:

            existing_expiry = self.normalize_datetimeMB(
                existing.expires_at
            )

            if (
                existing_expiry is None
                or existing_expiry > current_time
            ):
                raise UserAlreadyExistsErrorMB(
                    "Permission is already granted in this scope"
                )

        permission_data = {
            "user_id": user_id,
            "permission_id": permission_id,
            "scope_type": scope_type,
            "scope_id": scope_id,
            "scope_key": scope_key,
            "granted_by": granted_by,
            "grant_reason": grant_reason,
            "expires_at": normalized_expiry,
            "is_active": True,
        }

        try:
            if existing:

                user_permission = (
                    self.user_permission_repository.update_user_permissionMB(
                        existing,
                        {
                            "scope_type": scope_type,
                            "scope_id": scope_id,
                            "granted_by": granted_by,
                            "grant_reason": grant_reason,
                            "expires_at": normalized_expiry,
                            "is_active": True,
                            "created_at": current_time,
                        },
                    )
                )

            else:

                user_permission = (
                    self.user_permission_repository.create_user_permissionMB(
                        permission_data
                    )
                )

            self.db.commit()
            self.db.refresh(user_permission)

            return user_permission

        except IntegrityError:
            self.db.rollback()
            raise UserAlreadyExistsErrorMB(
                "Permission is already granted in this scope"
            )

        except Exception:
            self.db.rollback()
            raise

    def revoke_user_permissionMB(
        self,
        user_id: int,
        permission_id: int,
        scope_type: str,
        scope_id: int | None = None,
    ):

        self.validate_scopeMB(
            scope_type=scope_type,
            scope_id=scope_id,
        )

        scope_key = (
            "system"
            if scope_type == "system"
            else f"course:{scope_id}"
        )

        user_permission = (
            self.user_permission_repository.get_user_permissionMB(
                user_id=user_id,
                permission_id=permission_id,
                scope_key=scope_key,
            )
        )

        if not user_permission or not user_permission.is_active:
            raise UserNotFoundErrorMB(
                "Active direct permission not found"
            )

        try:
            self.user_permission_repository.remove_user_permissionMB(
                user_permission
            )

            self.db.commit()

            return True

        except Exception:
            self.db.rollback()
            raise

    def get_user_direct_permissionsMB(
        self,
        user_id: int,
        active_only: bool = True,
    ):

        user = self.db.get(
            UserModelMB,
            user_id,
        )

        if not user:
            raise UserNotFoundErrorMB("User not found")

        return self.user_permission_repository.get_user_permissionsMB(
            user_id=user_id,
            active_only=active_only,
        )