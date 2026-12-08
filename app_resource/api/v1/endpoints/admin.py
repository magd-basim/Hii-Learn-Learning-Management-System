from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app_resource.api.dependencies import (
    get_current_authenticated_userMB,
    get_db_sessionMB,
    require_permissionMB,
)
from app_resource.models.user import UserModelMB
from app_resource.schemas.admin import (
    AdminDashboardStatisticsSchemaMB,
    AdminUserListResponseSchemaMB,
    UserStatusUpdateSchemaMB,
)
from app_resource.schemas.course import CourseListResponseSchemaMB
from app_resource.schemas.enrollment import EnrollmentListResponseSchemaMB
from app_resource.services.admin_service import AdminServiceMB
from app_resource.services.user_service import UserServiceMB


router = APIRouter(
    prefix="/admin",
    tags=["Administration"],
)


@router.get(
    "/dashboard/statistics",
    response_model=AdminDashboardStatisticsSchemaMB,
)
def get_admin_dashboard_statistics_endpointMB(
    current_user: UserModelMB = Depends(
        require_permissionMB("user.read")
    ),
    db: Session = Depends(get_db_sessionMB),
):
    service = AdminServiceMB(db)

    return service.get_dashboard_statisticsMB()


@router.get(
    "/users",
    response_model=AdminUserListResponseSchemaMB,
)
def get_admin_users_endpointMB(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    search: str | None = Query(default=None, max_length=100),
    is_active: bool | None = Query(default=None),
    current_user: UserModelMB = Depends(
        require_permissionMB("user.read")
    ),
    db: Session = Depends(get_db_sessionMB),
):
    service = AdminServiceMB(db)

    return service.get_usersMB(
        page=page,
        page_size=page_size,
        search=search,
        is_active=is_active,
    )


@router.patch(
    "/users/{user_id}/status",
)
def update_admin_user_status_endpointMB(
    user_id: int,
    status_data: UserStatusUpdateSchemaMB,
    current_user: UserModelMB = Depends(
        require_permissionMB("user.update")
    ),
    db: Session = Depends(get_db_sessionMB),
):
    service = UserServiceMB(db)

    if status_data.is_active:
        user = service.activate_user_accountMB(user_id)
    else:
        user = service.deactivate_user_accountMB(user_id)

    return {
        "message": "User status updated successfully",
        "user_id": user.id,
        "is_active": user.is_active,
    }


@router.get(
    "/courses",
    response_model=CourseListResponseSchemaMB,
)
def get_admin_courses_endpointMB(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    search: str | None = Query(default=None, max_length=100),
    course_status: str | None = Query(
        default=None,
        alias="status",
        pattern=r"^(draft|published|archived)$",
    ),
    current_user: UserModelMB = Depends(
        require_permissionMB("course.read")
    ),
    db: Session = Depends(get_db_sessionMB),
):
    service = AdminServiceMB(db)

    return service.get_coursesMB(
        page=page,
        page_size=page_size,
        search=search,
        status=course_status,
    )


@router.get(
    "/enrollments",
    response_model=EnrollmentListResponseSchemaMB,
)
def get_admin_enrollments_endpointMB(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    course_id: int | None = Query(default=None, gt=0),
    student_id: int | None = Query(default=None, gt=0),
    enrollment_status: str | None = Query(
        default=None,
        alias="status",
        pattern=r"^(pending|active|completed|cancelled)$",
    ),
    current_user: UserModelMB = Depends(
        require_permissionMB("enrollment.read")
    ),
    db: Session = Depends(get_db_sessionMB),
):
    service = AdminServiceMB(db)

    return service.get_enrollmentsMB(
        page=page,
        page_size=page_size,
        course_id=course_id,
        student_id=student_id,
        status=enrollment_status,
    )
