from sqlalchemy.orm import Session

from app_resource.models.user import UserModelMB
from app_resource.repositories.permission_repository import (
    PermissionRepositoryMB,
)
from app_resource.repositories.user_permission_repository import (
    UserPermissionRepositoryMB,
)
from app_resource.repositories.user_permission_denial_repository import (
    UserPermissionDenialRepositoryMB,
)
from app_resource.services.role_service import RoleServiceMB
from app_resource.services.permission_service import PermissionServiceMB
from app_resource.services.role_hierarchy_service import (
    RoleHierarchyServiceMB,
)


class AuthorizationServiceMB:

    VALID_SCOPE_TYPES = ("system", "course")

    def __init__(self, db: Session):
        self.db = db
        self.role_service = RoleServiceMB(db)
        self.permission_service = PermissionServiceMB(db)
        self.permission_repository = PermissionRepositoryMB(db)
        self.user_permission_repository = UserPermissionRepositoryMB(db)
        self.denial_repository = UserPermissionDenialRepositoryMB(db)
        self.role_hierarchy_service = RoleHierarchyServiceMB(db)

    def validate_scopeMB(
        self,
        scope_type: str,
        scope_id: int | None,
    ):

        if scope_type not in self.VALID_SCOPE_TYPES:
            raise ValueError("Invalid authorization scope")

        if scope_type == "system" and scope_id is not None:
            raise ValueError(
                "System scope cannot have a scope ID"
            )

        if scope_type == "course" and (
            scope_id is None or scope_id <= 0
        ):
            raise ValueError(
                "Course authorization requires a valid course ID"
            )

    def get_inherited_permissionsMB(
        self,
        role_id: int,
    ):

        direct_permissions = (
            self.permission_repository.get_role_permissionsMB(
                role_id=role_id,
                active_only=True,
            )
        )

        inherited_permissions = (
            self.role_hierarchy_service.get_inherited_role_permissionsMB(
                role_id
            )
        )

        unique_permissions = {
            permission.id: permission
            for permission in (
                direct_permissions + inherited_permissions
            )
            if permission.is_active
        }

        return list(unique_permissions.values())

    def get_user_effective_permissionsMB(
        self,
        user_id: int,
        scope_type: str = "system",
        scope_id: int | None = None,
    ):

        self.validate_scopeMB(scope_type, scope_id)

        user = self.db.get(UserModelMB, user_id)

        if not user or not user.is_active:
            return []

        assignments = self.role_service.get_user_rolesMB(
            user_id=user_id,
            scope_type=scope_type,
            scope_id=scope_id,
            active_only=True,
        )

        effective_permissions = {}
        has_super_admin_role = False

        for assignment in assignments:

            role = assignment.role

            if not role or not role.is_active:
                continue

            if (
                role.code == "super_admin"
                and role.scope_type == "system"
                and role.is_system
            ):
                has_super_admin_role = True

            role_permissions = self.get_inherited_permissionsMB(
                role.id
            )

            for permission in role_permissions:
                effective_permissions[permission.id] = permission

        if has_super_admin_role:

            all_active_permissions = (
                self.permission_repository.get_permissionsMB(
                    active_only=True
                )
            )

            for permission in all_active_permissions:
                effective_permissions[permission.id] = permission

        direct_permissions = (
            self.user_permission_repository.get_active_user_permissionsMB(
                user_id=user_id,
                scope_type=scope_type,
                scope_id=scope_id,
            )
        )

        for direct_permission in direct_permissions:

            permission = direct_permission.permission

            if permission and permission.is_active:
                effective_permissions[permission.id] = permission

        # Remove explicitly denied permissions from the effective list.
        allowed_permissions = []

        for permission in effective_permissions.values():

            is_denied = (
                self.denial_repository.check_permission_denialMB(
                    user_id=user_id,
                    permission_id=permission.id,
                    scope_type=scope_type,
                    scope_id=scope_id,
                )
            )

            if not is_denied:
                allowed_permissions.append(permission)

        return sorted(
            allowed_permissions,
            key=lambda permission: permission.code,
        )

    def check_user_permissionMB(
        self,
        user_id: int,
        permission_code: str,
        scope_type: str = "system",
        scope_id: int | None = None,
    ) -> bool:

        self.validate_scopeMB(scope_type, scope_id)

        if not permission_code:
            return False

        user = self.db.get(UserModelMB, user_id)

        if not user or not user.is_active:
            return False

        permission = self.permission_repository.get_permission_by_codeMB(
            permission_code
        )

        if not permission or not permission.is_active:
            return False

        # Explicit denial always takes priority over grants.
        if self.denial_repository.check_permission_denialMB(
            user_id=user_id,
            permission_id=permission.id,
            scope_type=scope_type,
            scope_id=scope_id,
        ):
            return False

        assignments = self.role_service.get_user_rolesMB(
            user_id=user_id,
            scope_type=scope_type,
            scope_id=scope_id,
            active_only=True,
        )

        for assignment in assignments:

            role = assignment.role

            if not role or not role.is_active:
                continue

            if (
                role.code == "super_admin"
                and role.scope_type == "system"
                and role.is_system
            ):
                return True

        direct_permissions = (
            self.user_permission_repository.get_active_user_permissionsMB(
                user_id=user_id,
                scope_type=scope_type,
                scope_id=scope_id,
            )
        )

        for direct_permission in direct_permissions:

            if (
                direct_permission.permission_id == permission.id
                and direct_permission.permission
                and direct_permission.permission.is_active
            ):
                return True

        for assignment in assignments:

            role = assignment.role

            if not role or not role.is_active:
                continue

            role_permissions = self.get_inherited_permissionsMB(
                role.id
            )

            if any(
                inherited_permission.id == permission.id
                for inherited_permission in role_permissions
            ):
                return True

        return False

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

        self.validate_scopeMB(scope_type, scope_id)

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
            and assignment.role.is_active
            and assignment.role.code == role_code
            for assignment in assignments
        )

    def check_user_scope_accessMB(
        self,
        user_id: int,
        scope_type: str,
        scope_id: int | None = None,
    ) -> bool:

        self.validate_scopeMB(scope_type, scope_id)

        user = self.db.get(UserModelMB, user_id)

        if not user or not user.is_active:
            return False

        assignments = self.role_service.get_user_rolesMB(
            user_id=user_id,
            scope_type=scope_type,
            scope_id=scope_id,
            active_only=True,
        )

        return len(assignments) > 0

    def validate_role_assignmentMB(
        self,
        user_id: int,
        role_id: int,
        scope_type: str,
        scope_id: int | None = None,
    ) -> bool:

        self.validate_scopeMB(scope_type, scope_id)

        user = self.db.get(UserModelMB, user_id)

        if not user or not user.is_active:
            return False

        role = self.role_service.get_roleMB(role_id)

        if not role.is_active or role.scope_type != scope_type:
            return False

        return True

    def validate_permission_assignmentMB(
        self,
        role_id: int,
        permission_id: int,
    ) -> bool:

        role = self.role_service.get_roleMB(role_id)

        permission = self.permission_service.get_permissionMB(
            permission_id
        )

        if not role.is_active or not permission.is_active:
            return False

        existing_permissions = (
            self.permission_service.get_role_permissionsMB(
                role_id=role_id,
                active_only=False,
            )
        )

        return not any(
            item.id == permission_id
            for item in existing_permissions
        )