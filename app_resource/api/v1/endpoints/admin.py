from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app_resource.api.dependencies import (
    get_db_sessionMB,
    require_permissionMB,
)
from app_resource.schemas.session import UserSessionResponseSchemaMB
from app_resource.services.session_service import SessionServiceMB

from app_resource.models.user import UserModelMB
from app_resource.schemas.admin import (
    AdminDashboardStatisticsSchemaMB,
    AdminUserListResponseSchemaMB,
    UserStatusUpdateSchemaMB,
)
from app_resource.schemas.course import (
    CourseInstructorAssignmentSchemaMB,
    CourseListResponseSchemaMB,
    CourseResponseSchemaMB,
)
from app_resource.schemas.enrollment import (
    EnrollmentListResponseSchemaMB,
    EnrollmentResponseSchemaMB,
    EnrollmentStatusUpdateSchemaMB,
)
from app_resource.services.admin_service import (
    AdminCourseSectionServiceMB,
    AdminEnrollmentServiceMB,
    AdminServiceMB,
)
from app_resource.services.course_service import CourseServiceMB
from app_resource.services.user_service import UserServiceMB


router = APIRouter(
    prefix="/admin",
    tags=["Administration"],
)


@router.get(
    "/dashboard/statistics",
    response_model=AdminDashboardStatisticsSchemaMB,
    dependencies=[
        Depends(require_permissionMB("course.read")),
        Depends(require_permissionMB("enrollment.read")),
    ],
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
    
@router.get(
    "/users/{user_id}/sessions",
    response_model=list[UserSessionResponseSchemaMB],
)
def get_admin_user_sessions_endpointMB(
    user_id: int,
    current_user: UserModelMB = Depends(
        require_permissionMB("user.read")
    ),
    db: Session = Depends(get_db_sessionMB),
):
    service = SessionServiceMB(db)

    return service.get_user_sessionsMB(user_id)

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
    "/courses/{course_id}/instructors",
    response_model=list[dict],
)
def get_admin_course_instructors_endpointMB(
    course_id: int,
    current_user: UserModelMB = Depends(
        require_permissionMB("course.read")
    ),
    db: Session = Depends(get_db_sessionMB),
):
    service = CourseServiceMB(db)

    return service.get_course_instructorsMB(course_id)


@router.post(
    "/courses/{course_id}/instructors",
    status_code=201,
)
def assign_admin_course_instructor_endpointMB(
    course_id: int,
    assignment_data: CourseInstructorAssignmentSchemaMB,
    current_user: UserModelMB = Depends(
        require_permissionMB("course.assign_instructor")
    ),
    db: Session = Depends(get_db_sessionMB),
):
    service = CourseServiceMB(db)

    assignment = service.assign_instructorMB(
        course_id=course_id,
        assignment_data=assignment_data,
        assigned_by_user_id=current_user.id,
    )

    return {
        "message": "Instructor assigned successfully",
        "assignment_id": assignment.id,
        "course_id": course_id,
        "user_id": assignment.user_id,
        "role_id": assignment.role_id,
    }


@router.delete(
    "/courses/{course_id}/instructors/{user_id}",
)
def remove_admin_course_instructor_endpointMB(
    course_id: int,
    user_id: int,
    role_code: str = Query(
        default="instructor",
        pattern=r"^(instructor|assistant_instructor)$",
    ),
    current_user: UserModelMB = Depends(
        require_permissionMB("course.assign_instructor")
    ),
    db: Session = Depends(get_db_sessionMB),
):
    service = CourseServiceMB(db)

    service.remove_instructorMB(
        course_id=course_id,
        user_id=user_id,
        role_code=role_code,
    )

    return {
        "message": "Instructor assignment removed successfully",
    }


@router.post(
    "/courses/{course_id}/publish",
    response_model=CourseResponseSchemaMB,
)
def publish_admin_course_endpointMB(
    course_id: int,
    current_user: UserModelMB = Depends(
        require_permissionMB("course.publish")
    ),
    db: Session = Depends(get_db_sessionMB),
):
    service = AdminCourseSectionServiceMB(db)

    return service.publish_courseMB(
        course_id=course_id,
        user_id=current_user.id,
    )


@router.post(
    "/courses/{course_id}/unpublish",
    response_model=CourseResponseSchemaMB,
)
def unpublish_admin_course_endpointMB(
    course_id: int,
    current_user: UserModelMB = Depends(
        require_permissionMB("course.publish")
    ),
    db: Session = Depends(get_db_sessionMB),
):
    service = AdminCourseSectionServiceMB(db)

    return service.unpublish_courseMB(
        course_id=course_id,
        user_id=current_user.id,
    )


@router.post(
    "/courses/{course_id}/archive",
    response_model=CourseResponseSchemaMB,
)
def archive_admin_course_endpointMB(
    course_id: int,
    current_user: UserModelMB = Depends(
        require_permissionMB("course.archive")
    ),
    db: Session = Depends(get_db_sessionMB),
):
    service = CourseServiceMB(db)

    return service.archive_courseMB(course_id)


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


@router.patch(
    "/enrollments/{enrollment_id}/status",
    response_model=EnrollmentResponseSchemaMB,
)
def update_admin_enrollment_status_endpointMB(
    enrollment_id: int,
    status_data: EnrollmentStatusUpdateSchemaMB,
    current_user: UserModelMB = Depends(
        require_permissionMB("enrollment.update")
    ),
    db: Session = Depends(get_db_sessionMB),
):
    service = AdminEnrollmentServiceMB(db)

    return service.update_enrollment_statusMB(
        enrollment_id=enrollment_id,
        status_data=status_data,
        requesting_user_id=current_user.id,
    )
