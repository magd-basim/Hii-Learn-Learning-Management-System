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

        user = self.db.get(UserModelMB, user_id)

        if not user:
            raise UserNotFoundErrorMB("User not found")

        permission = self.permission_repository.get_permission_by_idMB(
            permission_id
        )

        if not permission or not permission.is_active:
            raise UserNotFoundErrorMB("Active permission not found")

        if scope_type not in self.VALID_SCOPE_TYPES:
            raise ValueError("Invalid denial scope")

        if scope_type == "system" and scope_id is not None:
            raise ValueError("System denial cannot have scope ID")

        if scope_type == "course" and scope_id is None:
            raise ValueError("Course denial requires scope ID")

        if not reason or not reason.strip():
            raise ValueError("Denial reason is required")

        if expires_at is not None:
            if expires_at <= datetime.now(timezone.utc):
                raise ValueError("Denial expiry must be in the future")

        if created_by is not None:
            creator = self.db.get(UserModelMB, created_by)

            if not creator or not creator.is_active:
                raise UserNotFoundErrorMB("Creating user not found or inactive")

        scope_key = (
            "system"
            if scope_type == "system"
            else f"course:{scope_id}"
        )

        existing = self.denial_repository.get_permission_denialMB(
            user_id,
            permission_id,
            scope_key,
        )

        try:
            if existing:

                if existing.is_active:
                    raise UserAlreadyExistsErrorMB(
                        "Active permission denial already exists"
                    )

                denial = self.denial_repository.update_permission_denialMB(
                    existing,
                    {
                        "scope_type": scope_type,
                        "scope_id": scope_id,
                        "reason": reason.strip(),
                        "created_by": created_by,
                        "expires_at": expires_at,
                        "is_active": True,
                        "created_at": datetime.now(timezone.utc),
                    },
                )

            else:

                denial = self.denial_repository.create_permission_denialMB({
                    "user_id": user_id,
                    "permission_id": permission_id,
                    "scope_type": scope_type,
                    "scope_id": scope_id,
                    "scope_key": scope_key,
                    "reason": reason.strip(),
                    "created_by": created_by,
                    "expires_at": expires_at,
                    "is_active": True,
                })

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

        scope_key = (
            "system"
            if scope_type == "system"
            else f"course:{scope_id}"
        )

        denial = self.denial_repository.get_permission_denialMB(
            user_id,
            permission_id,
            scope_key,
        )

        if not denial or not denial.is_active:
            raise UserNotFoundErrorMB("Active permission denial not found")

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

        return self.denial_repository.check_permission_denialMB(
            user_id=user_id,
            permission_id=permission_id,
            scope_type=scope_type,
            scope_id=scope_id,
        )