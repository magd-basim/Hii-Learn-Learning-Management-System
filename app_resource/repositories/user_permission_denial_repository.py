from datetime import datetime, timezone

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app_resource.models.user_permission_denial import (
    UserPermissionDenialModelMB,
)


class UserPermissionDenialRepositoryMB:

    def __init__(self, db: Session):
        self.db = db

    def create_permission_denialMB(
        self,
        denial_data: dict,
    ):

        denial = UserPermissionDenialModelMB(**denial_data)

        self.db.add(denial)
        self.db.flush()
        self.db.refresh(denial)

        return denial

    def get_permission_denialMB(
        self,
        user_id: int,
        permission_id: int,
        scope_key: str,
    ):

        statement = select(
            UserPermissionDenialModelMB
        ).where(
            UserPermissionDenialModelMB.user_id == user_id,
            UserPermissionDenialModelMB.permission_id == permission_id,
            UserPermissionDenialModelMB.scope_key == scope_key,
        )

        return self.db.scalar(statement)

    def check_permission_denialMB(
        self,
        user_id: int,
        permission_id: int,
        scope_type: str,
        scope_id: int | None = None,
    ) -> bool:

        now = datetime.now(timezone.utc)

        statement = select(
            UserPermissionDenialModelMB.id
        ).where(
            UserPermissionDenialModelMB.user_id == user_id,
            UserPermissionDenialModelMB.permission_id == permission_id,
            UserPermissionDenialModelMB.is_active.is_(True),
            or_(
                UserPermissionDenialModelMB.expires_at.is_(None),
                UserPermissionDenialModelMB.expires_at > now,
            ),
        )

        if scope_type == "system":

            statement = statement.where(
                UserPermissionDenialModelMB.scope_type == "system"
            )

        elif scope_type == "course":

            statement = statement.where(
                or_(
                    UserPermissionDenialModelMB.scope_type == "system",
                    (
                        (
                            UserPermissionDenialModelMB.scope_type
                            == "course"
                        )
                        & (
                            UserPermissionDenialModelMB.scope_id
                            == scope_id
                        )
                    ),
                )
            )

        return self.db.scalar(statement) is not None

    def get_user_permission_denialsMB(
        self,
        user_id: int,
        active_only: bool = False,
    ):

        statement = select(
            UserPermissionDenialModelMB
        ).where(
            UserPermissionDenialModelMB.user_id == user_id
        )

        if active_only:
            now = datetime.now(timezone.utc)

            statement = statement.where(
                UserPermissionDenialModelMB.is_active.is_(True),
                or_(
                    UserPermissionDenialModelMB.expires_at.is_(None),
                    UserPermissionDenialModelMB.expires_at > now,
                ),
            )

        return list(self.db.scalars(statement).all())

    def update_permission_denialMB(
        self,
        denial: UserPermissionDenialModelMB,
        update_data: dict,
    ):

        for field, value in update_data.items():
            setattr(denial, field, value)

        self.db.flush()
        self.db.refresh(denial)

        return denial