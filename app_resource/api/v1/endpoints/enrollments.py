
from fastapi import (
    APIRouter,
    Depends,
    Query,
    status,
)
from sqlalchemy.orm import Session

from app_resource.api.dependencies import (
    get_current_authenticated_userMB,
    get_db_sessionMB,
)
from app_resource.models.user import UserModelMB
from app_resource.schemas.enrollment import (
    EnrollmentListResponseSchemaMB,
    EnrollmentResponseSchemaMB,
    EnrollmentStatusUpdateSchemaMB,
)
from app_resource.services.enrollment_service import (
    EnrollmentServiceMB,
)


router = APIRouter(
    tags=["Student Enrollment"],
)


@router.post(
    "/courses/{course_id}/enroll",
    response_model=EnrollmentResponseSchemaMB,
    status_code=status.HTTP_201_CREATED,
)
def enroll_student_in_course_endpointMB(
    course_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = EnrollmentServiceMB(db)

    return service.enroll_student_in_courseMB(
        course_id=course_id,
        student_id=current_user.id,
    )


@router.get(
    "/enrollments/me",
    response_model=EnrollmentListResponseSchemaMB,
)
def get_my_enrollments_endpointMB(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    enrollment_status: str | None = Query(
        default=None,
        alias="status",
        pattern=r"^(pending|active|completed|cancelled)$",
    ),
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = EnrollmentServiceMB(db)

    return service.get_student_coursesMB(
        student_id=current_user.id,
        page=page,
        page_size=page_size,
        status=enrollment_status,
    )


@router.get(
    "/enrollments/me/{course_id}",
    response_model=EnrollmentResponseSchemaMB,
)
def get_my_course_enrollment_endpointMB(
    course_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = EnrollmentServiceMB(db)

    return service.get_student_enrollmentMB(
        student_id=current_user.id,
        course_id=course_id,
        requesting_user_id=current_user.id,
    )


@router.get(
    "/courses/{course_id}/students",
)
def get_course_students_endpointMB(
    course_id: int,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    enrollment_status: str | None = Query(
        default="active",
        alias="status",
        pattern=r"^(pending|active|completed|cancelled)$",
    ),
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = EnrollmentServiceMB(db)

    return service.get_course_studentsMB(
        course_id=course_id,
        requesting_user_id=current_user.id,
        page=page,
        page_size=page_size,
        status=enrollment_status,
    )


@router.get(
    "/courses/{course_id}/enrollments",
    response_model=EnrollmentListResponseSchemaMB,
)
def get_course_enrollments_endpointMB(
    course_id: int,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    enrollment_status: str | None = Query(
        default=None,
        alias="status",
        pattern=r"^(pending|active|completed|cancelled)$",
    ),
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = EnrollmentServiceMB(db)

    return service.get_course_enrollmentsMB(
        course_id=course_id,
        requesting_user_id=current_user.id,
        page=page,
        page_size=page_size,
        status=enrollment_status,
    )


@router.post(
    "/enrollments/{enrollment_id}/cancel",
    response_model=EnrollmentResponseSchemaMB,
)
def cancel_student_enrollment_endpointMB(
    enrollment_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = EnrollmentServiceMB(db)

    return service.cancel_student_enrollmentMB(
        enrollment_id=enrollment_id,
        requesting_user_id=current_user.id,
    )


@router.patch(
    "/enrollments/{enrollment_id}/status",
    response_model=EnrollmentResponseSchemaMB,
)
def update_enrollment_status_endpointMB(
    enrollment_id: int,
    status_data: EnrollmentStatusUpdateSchemaMB,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = EnrollmentServiceMB(db)

    return service.update_enrollment_statusMB(
        enrollment_id=enrollment_id,
        status_data=status_data,
        requesting_user_id=current_user.id,
    )


@router.get(
    "/courses/{course_id}/enrollment-statistics",
)
def get_course_enrollment_statistics_endpointMB(
    course_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = EnrollmentServiceMB(db)

    return service.get_course_enrollment_statisticsMB(
        course_id=course_id,
        requesting_user_id=current_user.id,
    )
