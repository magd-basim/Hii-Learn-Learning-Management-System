from app_resource.services.authorization_service import (
    AuthorizationServiceMB,
)
from app_resource.services.ownership_service import OwnershipServiceMB


class ResourceAccessServiceMB:

    def __init__(self, db):
        self.db = db
        self.authorization_service = AuthorizationServiceMB(db)
        self.ownership_service = OwnershipServiceMB()

    def get_resource_owner_idMB(
        self,
        resource,
    ) -> int | None:

        if resource is None:
            return None

        resource_owner_id = getattr(
            resource,
            "user_id",
            None,
        )

        if resource_owner_id is None:
            resource_owner_id = getattr(
                resource,
                "owner_id",
                None,
            )

        if resource_owner_id is None:
            resource_owner_id = getattr(
                resource,
                "created_by_user_id",
                None,
            )

        return resource_owner_id

    def check_resource_ownerMB(
        self,
        current_user_id: int,
        resource_owner_id: int | None,
    ) -> bool:

        if resource_owner_id is None:
            return False

        return self.ownership_service.is_resource_ownerMB(
            current_user_id=current_user_id,
            resource_owner_id=resource_owner_id,
        )

    def check_user_resource_relationshipMB(
        self,
        current_user_id: int,
        resource,
        course_role_code: str | None = None,
    ) -> str:

        if resource is None:
            return "unrelated"

        resource_owner_id = self.get_resource_owner_idMB(
            resource
        )

        if self.check_resource_ownerMB(
            current_user_id=current_user_id,
            resource_owner_id=resource_owner_id,
        ):
            return "owner"

        course_id = getattr(
            resource,
            "course_id",
            None,
        )

        if course_id is None:
            return "unrelated"

        has_scope_access = (
            self.authorization_service.check_user_scope_accessMB(
                user_id=current_user_id,
                scope_type="course",
                scope_id=course_id,
            )
        )

        if not has_scope_access:
            return "unrelated"

        if course_role_code:

            has_course_role = (
                self.authorization_service.check_user_roleMB(
                    user_id=current_user_id,
                    role_code=course_role_code,
                    scope_type="course",
                    scope_id=course_id,
                )
            )

            if has_course_role:
                return "course_role"

            return "unrelated"

        return "course_member"

    def check_user_resource_accessMB(
        self,
        current_user_id: int,
        resource,
        permission_code: str,
        action: str = "read",
        course_role_code: str | None = None,
    ) -> bool:

        relationship = self.check_user_resource_relationshipMB(
            current_user_id=current_user_id,
            resource=resource,
            course_role_code=course_role_code,
        )

        if relationship == "unrelated":
            return False

        course_id = getattr(
            resource,
            "course_id",
            None,
        )

        if course_id is None:
            return False

        # Owners must also pass the permission check.
        # Explicit Deny Rules are enforced by AuthorizationServiceMB.
        return self.authorization_service.check_user_permissionMB(
            user_id=current_user_id,
            permission_code=permission_code,
            scope_type="course",
            scope_id=course_id,
        )

    def check_user_resource_update_accessMB(
        self,
        current_user_id: int,
        resource,
        permission_code: str,
    ) -> bool:

        relationship = self.check_user_resource_relationshipMB(
            current_user_id=current_user_id,
            resource=resource,
        )

        if relationship == "unrelated":
            return False

        course_id = getattr(
            resource,
            "course_id",
            None,
        )

        if course_id is None:
            return False

        return self.authorization_service.check_user_permissionMB(
            user_id=current_user_id,
            permission_code=permission_code,
            scope_type="course",
            scope_id=course_id,
        )

    def check_user_resource_delete_accessMB(
        self,
        current_user_id: int,
        resource,
        permission_code: str,
    ) -> bool:

        relationship = self.check_user_resource_relationshipMB(
            current_user_id=current_user_id,
            resource=resource,
        )

        if relationship == "unrelated":
            return False

        course_id = getattr(
            resource,
            "course_id",
            None,
        )

        if course_id is None:
            return False

        return self.authorization_service.check_user_permissionMB(
            user_id=current_user_id,
            permission_code=permission_code,
            scope_type="course",
            scope_id=course_id,
        )

    def validate_resource_course_accessMB(
        self,
        current_user_id: int,
        resource,
        permission_code: str,
    ) -> bool:

        if resource is None:
            return False

        course_id = getattr(
            resource,
            "course_id",
            None,
        )

        if course_id is None:
            return False

        return self.authorization_service.check_user_permissionMB(
            user_id=current_user_id,
            permission_code=permission_code,
            scope_type="course",
            scope_id=course_id,
        )