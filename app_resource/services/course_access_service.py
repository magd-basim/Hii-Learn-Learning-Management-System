
from sqlalchemy.orm import Session

from app_resource.services.authorization_service import (
    AuthorizationServiceMB,
)
from app_resource.services.role_service import RoleServiceMB


class CourseAccessServiceMB:

    COURSE_ROLE_CODES = (
        "instructor",
        "assistant_instructor",
        "student",
    )

    def __init__(self, db: Session):
        self.db = db
        self.role_service = RoleServiceMB(db)
        self.authorization_service = AuthorizationServiceMB(db)

    def check_user_course_membershipMB(
        self,
        user_id: int,
        course_id: int,
    ) -> bool:

        assignments = self.role_service.get_user_rolesMB(
            user_id=user_id,
            scope_type="course",
            scope_id=course_id,
            active_only=True,
        )

        return any(
            assignment.scope_type == "course"
            and assignment.scope_id == course_id
            and assignment.role
            and assignment.role.code in self.COURSE_ROLE_CODES
            for assignment in assignments
        )

    def check_user_course_roleMB(
        self,
        user_id: int,
        course_id: int,
        role_code: str,
    ) -> bool:

        assignments = self.role_service.get_user_rolesMB(
            user_id=user_id,
            scope_type="course",
            scope_id=course_id,
            active_only=True,
        )

        return any(
            assignment.scope_type == "course"
            and assignment.scope_id == course_id
            and assignment.role
            and assignment.role.code == role_code
            for assignment in assignments
        )

    def check_user_course_permissionMB(
        self,
        user_id: int,
        course_id: int,
        permission_code: str,
    ) -> bool:

        return self.authorization_service.has_permissionMB(
            user_id=user_id,
            permission_code=permission_code,
            scope_type="course",
            scope_id=course_id,
        )

    def check_user_course_accessMB(
        self,
        user_id: int,
        course_id: int,
        permission_code: str = "course.read",
    ) -> bool:

        return self.check_user_course_permissionMB(
            user_id=user_id,
            course_id=course_id,
            permission_code=permission_code,
        )

    def validate_course_ownerMB(
        self,
        current_user_id: int,
        course_owner_id: int,
    ) -> bool:

        return current_user_id == course_owner_id

    def validate_course_instructorMB(
        self,
        user_id: int,
        course_id: int,
    ) -> bool:

        return self.check_user_course_roleMB(
            user_id=user_id,
            course_id=course_id,
            role_code="instructor",
        )
