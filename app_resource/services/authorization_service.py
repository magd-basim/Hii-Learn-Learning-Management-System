
from sqlalchemy.orm import Session

from app_resource.services.role_service import RoleServiceMB
from app_resource.services.permission_service import PermissionServiceMB


class AuthorizationServiceMB:

    def __init__(self, db: Session):
        self.db = db
        self.role_service = RoleServiceMB(db)
        self.permission_service = PermissionServiceMB(db)

    def get_user_effective_permissionsMB(
        self,
        user_id: int,
        scope_type: str = "system",
        scope_id: int | None = None,
    ):

        return self.permission_service.get_user_effective_permissionsMB(
            user_id=user_id,
            scope_type=scope_type,
            scope_id=scope_id,
        )

    def check_user_permissionMB(
        self,
        user_id: int,
        permission_code: str,
        scope_type: str = "system",
        scope_id: int | None = None,
    ) -> bool:

        if not permission_code:
            return False

        effective_permissions = (
            self.get_user_effective_permissionsMB(
                user_id=user_id,
                scope_type=scope_type,
                scope_id=scope_id,
            )
        )

        if any(
            permission.code == permission_code
            for permission in effective_permissions
        ):
            return True

        user_roles = self.role_service.get_user_rolesMB(
            user_id=user_id,
            scope_type=scope_type,
            scope_id=scope_id,
            active_only=True,
        )

        return any(
            assignment.role
            and assignment.role.code == "super_admin"
            and assignment.role.scope_type == "system"
            and assignment.role.is_system
            for assignment in user_roles
        )

    def has_permissionMB(
        self,
        user_id: int,
        permission_code: str,
        scope_type: str = "system",
        scope_id: int | None = None,
    ) -> bool:

        return self.check_user_permissionMB(
            user_id=user_id,
            permission_code=permission_code,
            scope_type=scope_type,
            scope_id=scope_id,
        )

    def check_user_roleMB(
        self,
        user_id: int,
        role_code: str,
        scope_type: str = "system",
        scope_id: int | None = None,
    ) -> bool:

        if not role_code:
            return False

        assignments = self.role_service.get_user_rolesMB(
            user_id=user_id,
            scope_type=scope_type,
            scope_id=scope_id,
            active_only=True,
        )

        return any(
            assignment.role
            and assignment.role.code == role_code
            for assignment in assignments
        )

    def check_user_scope_accessMB(
        self,
        user_id: int,
        scope_type: str,
        scope_id: int | None = None,
    ) -> bool:

        if scope_type not in ("system", "course"):
            raise ValueError("Invalid authorization scope")

        if scope_type == "system" and scope_id is not None:
            raise ValueError(
                "System scope cannot have a scope ID"
            )

        if scope_type == "course" and scope_id is None:
            raise ValueError(
                "Course scope requires a course ID"
            )

        assignments = self.role_service.get_user_rolesMB(
            user_id=user_id,
            scope_type=scope_type,
            scope_id=scope_id,
            active_only=True,
        )

        if scope_type == "system":
            return any(
                assignment.scope_type == "system"
                and assignment.role
                and assignment.role.is_active
                for assignment in assignments
            )

        return any(
            (
                assignment.scope_type == "system"
                and assignment.role
                and assignment.role.is_active
            )
            or (
                assignment.scope_type == "course"
                and assignment.scope_id == scope_id
                and assignment.role
                and assignment.role.is_active
            )
            for assignment in assignments
        )

    def validate_role_assignmentMB(
        self,
        role_id: int,
        scope_type: str,
        scope_id: int | None = None,
    ) -> bool:

        role = self.role_service.get_roleMB(role_id)

        if not role.is_active:
            raise ValueError(
                "Cannot assign an inactive role"
            )

        if role.scope_type != scope_type:
            raise ValueError(
                "Role scope does not match assignment scope"
            )

        if scope_type == "system" and scope_id is not None:
            raise ValueError(
                "System role assignment cannot have a scope ID"
            )

        if scope_type == "course" and (
            scope_id is None or scope_id <= 0
        ):
            raise ValueError(
                "Course role assignment requires a valid course ID"
            )

        if scope_type not in ("system", "course"):
            raise ValueError("Invalid role assignment scope")

        return True

    def validate_permission_assignmentMB(
        self,
        role_id: int,
        permission_id: int,
    ) -> bool:

        role = self.role_service.get_roleMB(role_id)

        if not role.is_active:
            raise ValueError(
                "Cannot assign permissions to an inactive role"
            )

        permission = self.permission_service.get_permissionMB(
            permission_id
        )

        if not permission.is_active:
            raise ValueError(
                "Cannot assign an inactive permission"
            )

        existing_permissions = (
            self.permission_service.get_role_permissionsMB(
                role_id=role_id,
                active_only=False,
            )
        )

        if any(
            item.id == permission_id
            for item in existing_permissions
        ):
            raise ValueError(
                "Permission is already assigned to this role"
            )

        return True
