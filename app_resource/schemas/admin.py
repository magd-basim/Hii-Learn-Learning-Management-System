from pydantic import BaseModel, Field

from app_resource.schemas.user import UserResponseSchemaMB
from app_resource.schemas.course import CourseResponseSchemaMB
from app_resource.schemas.enrollment import EnrollmentResponseSchemaMB


class UserStatusUpdateSchemaMB(BaseModel):
    is_active: bool


class AdminUserListResponseSchemaMB(BaseModel):
    items: list[UserResponseSchemaMB]
    total: int
    page: int
    page_size: int
    pages: int


class AdminDashboardStatisticsSchemaMB(BaseModel):
    total_users: int
    active_users: int
    total_courses: int
    published_courses: int
    total_enrollments: int
    completed_enrollments: int

    recent_users: list[UserResponseSchemaMB]
    recent_courses: list[CourseResponseSchemaMB]
    recent_enrollments: list[EnrollmentResponseSchemaMB]
