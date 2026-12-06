
from datetime import datetime, timezone

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app_resource.models.role import RoleModelMB
from app_resource.models.user import UserModelMB
from app_resource.models.user_role import UserRoleModelMB


class RoleRepositoryMB:

    def __init__(self, db: Session):
        self.db = db

    def create_roleMB(self, role_data: dict):

        role = RoleModelMB(**role_data)

        self.db.add(role)
        self.db.flush()
        self.db.refresh(role)

        return role

    def get_role_by_idMB(self, role_id: int):

        statement = select(RoleModelMB).where(
            RoleModelMB.id == role_id
        )

        return self.db.scalar(statement)

    def get_role_by_codeMB(self, code: str):

        statement = select(RoleModelMB).where(
            RoleModelMB.code == code
        )

        return self.db.scalar(statement)

    def get_role_by_nameMB(self, name: str):

        statement = select(RoleModelMB).where(
            RoleModelMB.name == name
        )

        return self.db.scalar(statement)

    def get_rolesMB(
        self,
        scope_type: str | None = None,
        active_only: bool = False,
    ):

        statement = select(RoleModelMB)

        if scope_type:
            statement = statement.where(
                RoleModelMB.scope_type == scope_type
            )

        if active_only:
            statement = statement.where(
                RoleModelMB.is_active.is_(True)
            )

        statement = statement.order_by(
            RoleModelMB.name
        )

        return list(
            self.db.scalars(statement).all()
        )

    def update_roleMB(
        self,
        role: RoleModelMB,
        update_data: dict,
    ):

        for field, value in update_data.items():
            setattr(role, field, value)

        self.db.flush()
        self.db.refresh(role)

        return role

    def delete_roleMB(
        self,
        role: RoleModelMB,
    ):

        self.db.delete(role)
        self.db.flush()

    def create_user_role_assignmentMB(
        self,
        assignment_data: dict,
    ):

        assignment = UserRoleModelMB(
            **assignment_data
        )

        self.db.add(assignment)
        self.db.flush()
        self.db.refresh(assignment)

        return assignment

    def get_user_role_assignmentMB(
        self,
        user_id: int,
        role_id: int,
        scope_key: str,
    ):

        statement = select(
            UserRoleModelMB
        ).where(
            UserRoleModelMB.user_id == user_id,
            UserRoleModelMB.role_id == role_id,
            UserRoleModelMB.scope_key == scope_key,
        )

        return self.db.scalar(statement)

    def get_user_role_assignmentsMB(
        self,
        user_id: int,
        scope_type: str | None = None,
        scope_id: int | None = None,
        active_only: bool = True,
    ):

        current_time = datetime.now(timezone.utc)

        statement = (
            select(UserRoleModelMB)
            .join(
                RoleModelMB,
                RoleModelMB.id == UserRoleModelMB.role_id,
            )
            .join(
                UserModelMB,
                UserModelMB.id == UserRoleModelMB.user_id,
            )
            .where(
                UserRoleModelMB.user_id == user_id,
            )
        )

        if active_only:

            statement = statement.where(
                UserModelMB.is_active.is_(True),
                UserRoleModelMB.is_active.is_(True),
                RoleModelMB.is_active.is_(True),
                or_(
                    UserRoleModelMB.starts_at.is_(None),
                    UserRoleModelMB.starts_at <= current_time,
                ),
                or_(
                    UserRoleModelMB.expires_at.is_(None),
                    UserRoleModelMB.expires_at > current_time,
                ),
            )

        if scope_type == "system":

            statement = statement.where(
                UserRoleModelMB.scope_type == "system"
            )

        elif scope_type == "course":

            statement = statement.where(
                or_(
                    UserRoleModelMB.scope_type == "system",
                    (
                        (UserRoleModelMB.scope_type == "course")
                        & (
                            UserRoleModelMB.scope_id
                            == scope_id
                        )
                    ),
                )
            )

        elif scope_type is not None:

            statement = statement.where(
                UserRoleModelMB.scope_type == scope_type
            )

        statement = statement.order_by(
            UserRoleModelMB.assigned_at.desc()
        )

        return list(
            self.db.scalars(statement).all()
        )

    def update_user_role_assignmentMB(
        self,
        assignment: UserRoleModelMB,
        update_data: dict,
    ):

        for field, value in update_data.items():
            setattr(assignment, field, value)

        self.db.flush()
        self.db.refresh(assignment)

        return assignment

    def delete_user_role_assignmentMB(
        self,
        assignment: UserRoleModelMB,
    ):

        self.db.delete(assignment)
        self.db.flush()
