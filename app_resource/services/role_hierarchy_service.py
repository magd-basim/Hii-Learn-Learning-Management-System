from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app_resource.core.exceptions import UserNotFoundErrorMB
from app_resource.models.role import RoleModelMB
from app_resource.repositories.permission_repository import (
    PermissionRepositoryMB,
)
from app_resource.repositories.role_hierarchy_repository import (
    RoleHierarchyRepositoryMB,
)


class RoleHierarchyServiceMB:

    def __init__(self, db: Session):
        self.db = db
        self.role_hierarchy_repository = RoleHierarchyRepositoryMB(db)
        self.permission_repository = PermissionRepositoryMB(db)

    def validate_role_hierarchyMB(
        self,
        parent_role_id: int,
        child_role_id: int,
    ) -> bool:

        if parent_role_id == child_role_id:
            return False

        parent_role = self.db.get(RoleModelMB, parent_role_id)
        child_role = self.db.get(RoleModelMB, child_role_id)

        if not parent_role or not child_role:
            raise UserNotFoundErrorMB("Role not found")

        if not parent_role.is_active or not child_role.is_active:
            raise ValueError("Inactive roles cannot be linked")

        if (
            parent_role.scope_type != "system"
            or child_role.scope_type != "system"
        ):
            raise ValueError(
                "Role hierarchy is supported for system roles only"
            )

        visited = set()
        pending_roles = [child_role_id]

        while pending_roles:

            current_role_id = pending_roles.pop()

            if current_role_id == parent_role_id:
                return False

            if current_role_id in visited:
                continue

            visited.add(current_role_id)

            pending_roles.extend(
                self.role_hierarchy_repository.get_child_role_idsMB(
                    current_role_id
                )
            )

        return True

    def create_role_hierarchyMB(
        self,
        parent_role_id: int,
        child_role_id: int,
    ):

        is_valid = self.validate_role_hierarchyMB(
            parent_role_id,
            child_role_id,
        )

        if not is_valid:
            raise ValueError("Circular or invalid role hierarchy")

        existing = (
            self.role_hierarchy_repository.get_role_hierarchyMB(
                parent_role_id,
                child_role_id,
            )
        )

        if existing:
            raise ValueError("Role hierarchy already exists")

        try:
            hierarchy = (
                self.role_hierarchy_repository.create_role_hierarchyMB(
                    parent_role_id,
                    child_role_id,
                )
            )

            self.db.commit()
            self.db.refresh(hierarchy)

            return hierarchy

        except IntegrityError:
            self.db.rollback()
            raise ValueError("Role hierarchy already exists")

        except Exception:
            self.db.rollback()
            raise

    def check_role_inheritanceMB(
        self,
        parent_role_id: int,
        child_role_id: int,
    ) -> bool:

        visited = set()
        pending_roles = [parent_role_id]

        while pending_roles:

            current_role_id = pending_roles.pop()

            if current_role_id == child_role_id:
                return True

            if current_role_id in visited:
                continue

            visited.add(current_role_id)

            pending_roles.extend(
                self.role_hierarchy_repository.get_child_role_idsMB(
                    current_role_id
                )
            )

        return False

    def get_inherited_role_permissionsMB(
        self,
        role_id: int,
    ):

        role = self.db.get(RoleModelMB, role_id)

        if not role:
            raise UserNotFoundErrorMB("Role not found")

        inherited_role_ids = []
        visited = {role_id}
        pending_roles = [role_id]

        while pending_roles:

            current_role_id = pending_roles.pop()

            child_role_ids = (
                self.role_hierarchy_repository.get_child_role_idsMB(
                    current_role_id
                )
            )

            for child_role_id in child_role_ids:

                if child_role_id in visited:
                    continue

                child_role = self.db.get(
                    RoleModelMB,
                    child_role_id,
                )

                if not child_role or not child_role.is_active:
                    continue

                visited.add(child_role_id)
                inherited_role_ids.append(child_role_id)
                pending_roles.append(child_role_id)

        permissions = []

        for inherited_role_id in inherited_role_ids:

            permissions.extend(
                self.permission_repository.get_role_permissionsMB(
                    inherited_role_id,
                    active_only=True,
                )
            )

        unique_permissions = {
            permission.id: permission
            for permission in permissions
        }

        return list(unique_permissions.values())