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
from app_resource.repositories.user_permission_denial_repository import (
    UserPermissionDenialRepositoryMB,
)


class PermissionDenialServiceMB:

    VALID_SCOPE_TYPES = ("system", "course")

    def __init__(self, db: Session):
        self.db = db
        self.denial_repository = UserPermissionDenialRepositoryMB(db)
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
            raise ValueError("Invalid denial scope")

        if scope_type == "system" and scope_id is not None:
            raise ValueError(
                "System denial cannot have scope ID"
            )

        if scope_type == "course" and (
            scope_id is None or scope_id <= 0
        ):
            raise ValueError(
                "Course denial requires a valid course ID"
            )

    def create_permission_denialMB(
        self,
        user_id: int,
        permission_id: int,
        scope_type: str,
        reason: str,
        created_by: int | None = None,
        scope_id: int | None = None,
        expires_at: datetime | None = None,
    ):

        user = self.db.get(
            UserModelMB,
            user_id,
        )

        if not user:
            raise UserNotFoundErrorMB("User not found")

        if not user.is_active:
            raise ValueError(
                "Cannot create a permission denial for an inactive user"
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

        if not reason or not reason.strip():
            raise ValueError("Denial reason is required")

        normalized_expiry = self.normalize_datetimeMB(
            expires_at
        )

        current_time = datetime.now(timezone.utc)

        if (
            normalized_expiry is not None
            and normalized_expiry <= current_time
        ):
            raise ValueError(
                "Denial expiry must be in the future"
            )

        if created_by is not None:

            creator = self.db.get(
                UserModelMB,
                created_by,
            )

            if not creator or not creator.is_active:
                raise UserNotFoundErrorMB(
                    "Creating user not found or inactive"
                )

        scope_key = (
            "system"
            if scope_type == "system"
            else f"course:{scope_id}"
        )

        existing = self.denial_repository.get_permission_denialMB(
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
                    "Active permission denial already exists"
                )

        denial_data = {
            "user_id": user_id,
            "permission_id": permission_id,
            "scope_type": scope_type,
            "scope_id": scope_id,
            "scope_key": scope_key,
            "reason": reason.strip(),
            "created_by": created_by,
            "expires_at": normalized_expiry,
            "is_active": True,
        }

        try:
            if existing:

                denial = (
                    self.denial_repository.update_permission_denialMB(
                        existing,
                        {
                            "scope_type": scope_type,
                            "scope_id": scope_id,
                            "reason": reason.strip(),
                            "created_by": created_by,
                            "expires_at": normalized_expiry,
                            "is_active": True,
                            "created_at": current_time,
                        },
                    )
                )

            else:

                denial = (
                    self.denial_repository.create_permission_denialMB(
                        denial_data
                    )
                )

            self.db.commit()
            self.db.refresh(denial)

            return denial

        except IntegrityError:
            self.db.rollback()
            raise UserAlreadyExistsErrorMB(
                "Active permission denial already exists"
            )

        except Exception:
            self.db.rollback()
            raise

    def remove_permission_denialMB(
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

        denial = self.denial_repository.get_permission_denialMB(
            user_id=user_id,
            permission_id=permission_id,
            scope_key=scope_key,
        )

        if not denial or not denial.is_active:
            raise UserNotFoundErrorMB(
                "Active permission denial not found"
            )

        try:
            self.denial_repository.update_permission_denialMB(
                denial,
                {"is_active": False},
            )

            self.db.commit()

            return True

        except Exception:
            self.db.rollback()
            raise

    def check_permission_denialMB(
        self,
        user_id: int,
        permission_id: int,
        scope_type: str,
        scope_id: int | None = None,
    ) -> bool:

        self.validate_scopeMB(
            scope_type=scope_type,
            scope_id=scope_id,
        )

        return self.denial_repository.check_permission_denialMB(
            user_id=user_id,
            permission_id=permission_id,
            scope_type=scope_type,
            scope_id=scope_id,
        )