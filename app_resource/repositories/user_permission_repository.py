from datetime import datetime, timezone

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app_resource.models.user_permission import UserPermissionModelMB


class UserPermissionRepositoryMB:

    def __init__(self, db: Session):
        self.db = db

    def create_user_permissionMB(
        self,
        permission_data: dict,
    ):

        user_permission = UserPermissionModelMB(
            **permission_data
        )

        self.db.add(user_permission)
        self.db.flush()
        self.db.refresh(user_permission)

        return user_permission

    def get_user_permissionMB(
        self,
        user_id: int,
        permission_id: int,
        scope_key: str,
    ):

        statement = select(UserPermissionModelMB).where(
            UserPermissionModelMB.user_id == user_id,
            UserPermissionModelMB.permission_id == permission_id,
            UserPermissionModelMB.scope_key == scope_key,
        )

        return self.db.scalar(statement)

    def get_user_permissionsMB(
        self,
        user_id: int,
        active_only: bool = False,
    ):

        statement = select(UserPermissionModelMB).where(
            UserPermissionModelMB.user_id == user_id
        )

        if active_only:
            now = datetime.now(timezone.utc)

            statement = statement.where(
                UserPermissionModelMB.is_active.is_(True),
                or_(
                    UserPermissionModelMB.expires_at.is_(None),
                    UserPermissionModelMB.expires_at > now,
                ),
            )

        statement = statement.order_by(
            UserPermissionModelMB.created_at.desc()
        )

        return list(self.db.scalars(statement).all())

    def get_active_user_permissionsMB(
        self,
        user_id: int,
        scope_type: str,
        scope_id: int | None = None,
    ):

        now = datetime.now(timezone.utc)

        statement = select(UserPermissionModelMB).where(
            UserPermissionModelMB.user_id == user_id,
            UserPermissionModelMB.is_active.is_(True),
            or_(
                UserPermissionModelMB.expires_at.is_(None),
                UserPermissionModelMB.expires_at > now,
            ),
        )

        if scope_type == "system":

            statement = statement.where(
                UserPermissionModelMB.scope_type == "system"
            )

        elif scope_type == "course":

            statement = statement.where(
                or_(
                    UserPermissionModelMB.scope_type == "system",
                    (
                        (UserPermissionModelMB.scope_type == "course")
                        & (UserPermissionModelMB.scope_id == scope_id)
                    ),
                )
            )

        return list(self.db.scalars(statement).all())

    def update_user_permissionMB(
        self,
        user_permission: UserPermissionModelMB,
        update_data: dict,
    ):

        for field, value in update_data.items():
            setattr(user_permission, field, value)

        self.db.flush()
        self.db.refresh(user_permission)

        return user_permission

    def remove_user_permissionMB(
        self,
        user_permission: UserPermissionModelMB,
    ):

        user_permission.is_active = False

        self.db.flush()

        return user_permission