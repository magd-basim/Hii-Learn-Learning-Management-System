from math import ceil

from sqlalchemy.orm import Session

from app_resource.core.exceptions import PermissionDeniedErrorMB
from app_resource.repositories.admin_repository import (
    AdminRepositoryMB,
)
from app_resource.services.authorization_service import (
    AuthorizationServiceMB,
)
from app_resource.services.course_content_service import (
    CourseSectionServiceMB,
)
from app_resource.services.enrollment_service import (
    EnrollmentServiceMB,
)


class AdminCourseSectionServiceMB(CourseSectionServiceMB):

    def require_course_permissionMB(
        self,
        user_id: int,
        course_id: int,
        permission_code: str,
    ):
        allowed = self.authorization_service.check_user_permissionMB(
            user_id=user_id,
            permission_code=permission_code,
            scope_type="system",
        )

        if not allowed:
            raise PermissionDeniedErrorMB(
                "You do not have system permission to manage this course"
            )


class AdminEnrollmentServiceMB(EnrollmentServiceMB):

    def require_course_permissionMB(
        self,
        user_id: int,
        course_id: int,
        permission_code: str,
    ):
        allowed = self.authorization_service.check_user_permissionMB(
            user_id=user_id,
            permission_code=permission_code,
            scope_type="system",
        )

        if not allowed:
            raise PermissionDeniedErrorMB(
                "You do not have system permission to manage enrollments"
            )


class AdminServiceMB:

    def __init__(self, db: Session):
        self.db = db
        self.admin_repository = AdminRepositoryMB(db)

    @staticmethod
    def build_paginated_responseMB(
        items: list,
        total: int,
        page: int,
        page_size: int,
    ):
        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "pages": ceil(total / page_size) if total else 0,
        }

    def get_dashboard_statisticsMB(self):
        return {
            "total_users": self.admin_repository.count_usersMB(),
            "active_users": self.admin_repository.count_usersMB(
                active_only=True
            ),
            "total_courses": self.admin_repository.count_coursesMB(),
            "published_courses": self.admin_repository.count_coursesMB(
                published_only=True
            ),
            "total_enrollments": self.admin_repository.count_enrollmentsMB(),
            "completed_enrollments": (
                self.admin_repository.count_enrollmentsMB(
                    status="completed"
                )
            ),
            "recent_users": self.admin_repository.get_recent_usersMB(),
            "recent_courses": self.admin_repository.get_recent_coursesMB(),
            "recent_enrollments": (
                self.admin_repository.get_recent_enrollmentsMB()
            ),
        }

    def get_usersMB(
        self,
        page: int = 1,
        page_size: int = 20,
        search: str | None = None,
        is_active: bool | None = None,
    ):
        items, total = self.admin_repository.get_usersMB(
            page=page,
            page_size=page_size,
            search=search,
            is_active=is_active,
        )

        return self.build_paginated_responseMB(
            items,
            total,
            page,
            page_size,
        )

    def get_coursesMB(
        self,
        page: int = 1,
        page_size: int = 20,
        search: str | None = None,
        status: str | None = None,
    ):
        items, total = self.admin_repository.get_coursesMB(
            page=page,
            page_size=page_size,
            search=search,
            status=status,
        )

        return self.build_paginated_responseMB(
            items,
            total,
            page,
            page_size,
        )

    def get_enrollmentsMB(
        self,
        page: int = 1,
        page_size: int = 20,
        course_id: int | None = None,
        student_id: int | None = None,
        status: str | None = None,
    ):
        items, total = self.admin_repository.get_enrollmentsMB(
            page=page,
            page_size=page_size,
            course_id=course_id,
            student_id=student_id,
            status=status,
        )

        return self.build_paginated_responseMB(
            items,
            total,
            page,
            page_size,
        )
