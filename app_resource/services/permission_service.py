from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app_resource.core.exceptions import (
    UserAlreadyExistsErrorMB,
    UserNotFoundErrorMB,
)
from app_resource.repositories.permission_repository import (
    PermissionRepositoryMB,
)
from app_resource.repositories.role_repository import (
    RoleRepositoryMB,
)
from app_resource.repositories.user_repository import (
    UserRepositoryMB,
)
from app_resource.schemas.permission import (
    PermissionCreateSchemaMB,
    PermissionUpdateSchemaMB,
)


class PermissionServiceMB:

    def __init__(self, db: Session):
        self.db = db
        self.permission_repository = PermissionRepositoryMB(db)
        self.role_repository = RoleRepositoryMB(db)
        self.user_repository = UserRepositoryMB(db)

    def create_permissionMB(
        self,
        permission_data: PermissionCreateSchemaMB,
    ):

        if self.permission_repository.get_permission_by_codeMB(
            permission_data.code
        ):
            raise UserAlreadyExistsErrorMB(
                "Permission code already exists"
            )

        try:
            permission = (
                self.permission_repository.create_permissionMB({
                    **permission_data.model_dump(),
                    "is_active": True,
                })
            )

            self.db.commit()
            self.db.refresh(permission)

            return permission

        except IntegrityError:
            self.db.rollback()
            raise UserAlreadyExistsErrorMB(
                "Permission code already exists"
            )

        except Exception:
            self.db.rollback()
            raise

    def get_permissionMB(self, permission_id: int):

        permission = (
            self.permission_repository.get_permission_by_idMB(
                permission_id
            )
        )

        if not permission:
            raise UserNotFoundErrorMB(
                "Permission not found"
            )

        return permission

    def get_permissionsMB(self, active_only: bool = False):

        return self.permission_repository.get_permissionsMB(
            active_only=active_only
        )

    def update_permissionMB(
        self,
        permission_id: int,
        update_data: PermissionUpdateSchemaMB,
    ):

        permission = self.get_permissionMB(permission_id)

        data = update_data.model_dump(
            exclude_unset=True,
            exclude_none=True,
        )

        if not data:
            return permission

        try:
            permission = (
                self.permission_repository.update_permissionMB(
                    permission,
                    data,
                )
            )

            self.db.commit()
            self.db.refresh(permission)

            return permission

        except Exception:
            self.db.rollback()
            raise

    def delete_permissionMB(self, permission_id: int):

        permission = self.get_permissionMB(permission_id)

        try:
            self.permission_repository.delete_permissionMB(
                permission
            )

            self.db.commit()

            return True

        except Exception:
            self.db.rollback()
            raise

    def assign_permission_to_roleMB(
        self,
        role_id: int,
        permission_id: int,
    ):

        role = self.role_repository.get_role_by_idMB(role_id)

        if not role:
            raise UserNotFoundErrorMB("Role not found")

        if not role.is_active:
            raise ValueError(
                "Cannot assign permissions to an inactive role"
            )

        permission = self.get_permissionMB(permission_id)

        if not permission.is_active:
            raise ValueError(
                "Cannot assign an inactive permission"
            )

        existing_assignment = (
            self.permission_repository.get_role_permissionMB(
                role_id,
                permission_id,
            )
        )

        if existing_assignment:
            raise UserAlreadyExistsErrorMB(
                "Permission is already assigned to this role"
            )

        try:
            assignment = (
                self.permission_repository.assign_permission_to_roleMB(
                    role_id,
                    permission_id,
                )
            )

            self.db.commit()

            return assignment

        except IntegrityError:
            self.db.rollback()
            raise UserAlreadyExistsErrorMB(
                "Permission is already assigned to this role"
            )

        except Exception:
            self.db.rollback()
            raise

    def remove_permission_from_roleMB(
        self,
        role_id: int,
        permission_id: int,
    ):

        role = self.role_repository.get_role_by_idMB(role_id)

        if not role:
            raise UserNotFoundErrorMB("Role not found")

        assignment = (
            self.permission_repository.get_role_permissionMB(
                role_id,
                permission_id,
            )
        )

        if not assignment:
            raise UserNotFoundErrorMB(
                "Role permission assignment not found"
            )

        try:
            self.permission_repository.remove_permission_from_roleMB(
                assignment
            )

            self.db.commit()

            return True

        except Exception:
            self.db.rollback()
            raise

    def get_role_permissionsMB(
        self,
        role_id: int,
        active_only: bool = False,
    ):

        role = self.role_repository.get_role_by_idMB(role_id)

        if not role:
            raise UserNotFoundErrorMB("Role not found")

        return self.permission_repository.get_role_permissionsMB(
            role_id=role_id,
            active_only=active_only,
        )

    def get_user_effective_permissionsMB(
        self,
        user_id: int,
        scope_type: str | None = None,
        scope_id: int | None = None,
    ):

        user = self.user_repository.get_user_by_idMB(user_id)

        if not user:
            raise UserNotFoundErrorMB("User not found")

        if scope_type not in (None, "system", "course"):
            raise ValueError("Invalid permission scope type")

        if scope_type == "course" and scope_id is None:
            raise ValueError(
                "Course scope requires a course ID"
            )

        assignments = self.role_repository.get_user_role_assignmentsMB(
            user_id=user_id,
            scope_type=scope_type,
            scope_id=scope_id,
            active_only=True,
        )

        active_role_ids = [
            assignment.role_id
            for assignment in assignments
            if assignment.role and assignment.role.is_active
        ]

        return self.permission_repository.get_permissions_for_rolesMB(
            active_role_ids
        )