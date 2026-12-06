
from sqlalchemy.orm import Session

from app_resource.services.role_service import RoleServiceMB
from app_resource.services.permission_service import PermissionServiceMB


class AuthorizationServiceMB:

    def __init__(self, db: Session):
        self.db = db
        self.role_service = RoleServiceMB(db)
        self.permission_service = PermissionServiceMB(db)

    def has_permissionMB(
        self,
        user_id: int,
        permission_code: str,
        scope_type: str = "system",
        scope_id: int | None = None,
    ) -> bool:

        if scope_type not in ("system", "course"):
            raise ValueError("Invalid authorization scope")

        if scope_type == "course" and scope_id is None:
            raise ValueError(
                "Course authorization requires a course ID"
            )

        user_roles = self.role_service.get_user_rolesMB(
            user_id=user_id,
            scope_type=scope_type,
            scope_id=scope_id,
            active_only=True,
        )

        for assignment in user_roles:

            if (
                assignment.role
                and assignment.role.code == "super_admin"
                and assignment.role.scope_type == "system"
                and assignment.role.is_system
            ):
                return True

        effective_permissions = (
            self.permission_service.get_user_effective_permissionsMB(
                user_id=user_id,
                scope_type=scope_type,
                scope_id=scope_id,
            )
        )

        return any(
            permission.code == permission_code
            for permission in effective_permissions
        )
