from sqlalchemy import select
from sqlalchemy.orm import Session

from app_resource.models.permission import PermissionModelMB
from app_resource.models.role_permission import RolePermissionModelMB


class PermissionRepositoryMB:

    def __init__(self, db: Session):
        self.db = db

    def create_permissionMB(self, permission_data: dict):

        permission = PermissionModelMB(**permission_data)

        self.db.add(permission)
        self.db.flush()
        self.db.refresh(permission)

        return permission

    def get_permission_by_idMB(self, permission_id: int):

        statement = select(PermissionModelMB).where(
            PermissionModelMB.id == permission_id
        )

        return self.db.scalar(statement)

    def get_permission_by_codeMB(self, code: str):

        statement = select(PermissionModelMB).where(
            PermissionModelMB.code == code
        )

        return self.db.scalar(statement)

    def get_permissionsMB(self, active_only: bool = False):

        statement = select(PermissionModelMB)

        if active_only:
            statement = statement.where(
                PermissionModelMB.is_active.is_(True)
            )

        statement = statement.order_by(
            PermissionModelMB.resource,
            PermissionModelMB.action,
        )

        return list(self.db.scalars(statement).all())

    def update_permissionMB(
        self,
        permission: PermissionModelMB,
        update_data: dict,
    ):

        for field, value in update_data.items():
            setattr(permission, field, value)

        self.db.flush()
        self.db.refresh(permission)

        return permission

    def delete_permissionMB(
        self,
        permission: PermissionModelMB,
    ):

        self.db.delete(permission)
        self.db.flush()

    def get_role_permissionMB(
        self,
        role_id: int,
        permission_id: int,
    ):

        statement = select(RolePermissionModelMB).where(
            RolePermissionModelMB.role_id == role_id,
            RolePermissionModelMB.permission_id == permission_id,
        )

        return self.db.scalar(statement)

    def assign_permission_to_roleMB(
        self,
        role_id: int,
        permission_id: int,
    ):

        role_permission = RolePermissionModelMB(
            role_id=role_id,
            permission_id=permission_id,
        )

        self.db.add(role_permission)
        self.db.flush()

        return role_permission

    def remove_permission_from_roleMB(
        self,
        role_permission: RolePermissionModelMB,
    ):

        self.db.delete(role_permission)
        self.db.flush()

    def get_role_permissionsMB(
        self,
        role_id: int,
        active_only: bool = False,
    ):

        statement = (
            select(PermissionModelMB)
            .join(
                RolePermissionModelMB,
                RolePermissionModelMB.permission_id
                == PermissionModelMB.id,
            )
            .where(
                RolePermissionModelMB.role_id == role_id
            )
        )

        if active_only:
            statement = statement.where(
                PermissionModelMB.is_active.is_(True)
            )

        statement = statement.order_by(
            PermissionModelMB.code
        )

        return list(self.db.scalars(statement).all())

    def get_permissions_for_rolesMB(
        self,
        role_ids: list[int],
    ):

        if not role_ids:
            return []

        statement = (
            select(PermissionModelMB)
            .join(
                RolePermissionModelMB,
                RolePermissionModelMB.permission_id
                == PermissionModelMB.id,
            )
            .where(
                RolePermissionModelMB.role_id.in_(role_ids),
                PermissionModelMB.is_active.is_(True),
            )
            .distinct()
            .order_by(PermissionModelMB.code)
        )

        return list(self.db.scalars(statement).all())