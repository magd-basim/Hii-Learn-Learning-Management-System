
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
    require_permissionMB,
)
from app_resource.models.user import UserModelMB
from app_resource.schemas.course import (
    CourseCreateSchemaMB,
    CourseInstructorAssignmentSchemaMB,
    CourseListResponseSchemaMB,
    CourseResponseSchemaMB,
    CourseStatusUpdateSchemaMB,
    CourseUpdateSchemaMB,
)
from app_resource.services.course_service import CourseServiceMB


router = APIRouter(
    prefix="/courses",
    tags=["Course Management"],
)


@router.post(
    "",
    response_model=CourseResponseSchemaMB,
    status_code=status.HTTP_201_CREATED,
)
def create_course_endpointMB(
    course_data: CourseCreateSchemaMB,
    current_user: UserModelMB = Depends(
        require_permissionMB("course.create")
    ),
    db: Session = Depends(get_db_sessionMB),
):

    course_service = CourseServiceMB(db)

    return course_service.create_courseMB(
        course_data=course_data,
        created_by=current_user.id,
    )


@router.get(
    "/catalog",
    response_model=CourseListResponseSchemaMB,
)
def get_public_course_catalog_endpointMB(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    search: str | None = Query(default=None, max_length=100),
    level: str | None = Query(
        default=None,
        pattern=r"^(beginner|intermediate|advanced|all_levels)$",
    ),
    db: Session = Depends(get_db_sessionMB),
):

    course_service = CourseServiceMB(db)

    return course_service.get_coursesMB(
        page=page,
        page_size=page_size,
        status="published",
        visibility="public",
        level=level,
        search=search,
        published_only=True,
    )


@router.get(
    "/mine",
    response_model=CourseListResponseSchemaMB,
)
def get_my_courses_endpointMB(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    course_service = CourseServiceMB(db)

    return course_service.get_my_coursesMB(
        user_id=current_user.id,
        page=page,
        page_size=page_size,
    )


@router.get(
    "/public/{slug}",
    response_model=CourseResponseSchemaMB,
)
def get_public_course_by_slug_endpointMB(
    slug: str,
    db: Session = Depends(get_db_sessionMB),
):

    course_service = CourseServiceMB(db)

    return course_service.get_public_course_by_slugMB(slug)


@router.delete(
    "/{course_id}/instructors/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_course_instructor_endpointMB(
    course_id: int,
    user_id: int,
    role_code: str = Query(
        default="instructor",
        pattern=r"^(instructor|assistant_instructor)$",
    ),
    current_user: UserModelMB = Depends(
        require_permissionMB(
            "course.assign_instructor",
            scope_type="course",
            scope_id_param="course_id",
        )
    ),
    db: Session = Depends(get_db_sessionMB),
):

    course_service = CourseServiceMB(db)

    course_service.remove_instructorMB(
        course_id=course_id,
        user_id=user_id,
        role_code=role_code,
    )

    return None


@router.get(
    "/{course_id}",
    response_model=CourseResponseSchemaMB,
)
def get_course_details_endpointMB(
    course_id: int,
    current_user: UserModelMB = Depends(
        require_permissionMB(
            "course.read",
            scope_type="course",
            scope_id_param="course_id",
        )
    ),
    db: Session = Depends(get_db_sessionMB),
):

    course_service = CourseServiceMB(db)

    return course_service.get_courseMB(course_id)


@router.put(
    "/{course_id}",
    response_model=CourseResponseSchemaMB,
)
def update_course_endpointMB(
    course_id: int,
    update_data: CourseUpdateSchemaMB,
    current_user: UserModelMB = Depends(
        require_permissionMB(
            "course.update",
            scope_type="course",
            scope_id_param="course_id",
        )
    ),
    db: Session = Depends(get_db_sessionMB),
):

    course_service = CourseServiceMB(db)

    return course_service.update_courseMB(
        course_id=course_id,
        update_data=update_data,
    )


@router.patch(
    "/{course_id}/status",
    response_model=CourseResponseSchemaMB,
)
def update_course_status_endpointMB(
    course_id: int,
    status_data: CourseStatusUpdateSchemaMB,
    current_user: UserModelMB = Depends(
        require_permissionMB(
            "course.update",
            scope_type="course",
            scope_id_param="course_id",
        )
    ),
    db: Session = Depends(get_db_sessionMB),
):

    course_service = CourseServiceMB(db)

    return course_service.update_course_statusMB(
        course_id=course_id,
        new_status=status_data.status,
    )


@router.post(
    "/{course_id}/archive",
    response_model=CourseResponseSchemaMB,
)
def archive_course_endpointMB(
    course_id: int,
    current_user: UserModelMB = Depends(
        require_permissionMB(
            "course.archive",
            scope_type="course",
            scope_id_param="course_id",
        )
    ),
    db: Session = Depends(get_db_sessionMB),
):

    course_service = CourseServiceMB(db)

    return course_service.archive_courseMB(course_id)


@router.delete(
    "/{course_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_course_endpointMB(
    course_id: int,
    current_user: UserModelMB = Depends(
        require_permissionMB(
            "course.delete",
            scope_type="course",
            scope_id_param="course_id",
        )
    ),
    db: Session = Depends(get_db_sessionMB),
):

    course_service = CourseServiceMB(db)

    course_service.delete_courseMB(course_id)

    return None


@router.post(
    "/{course_id}/instructors",
    status_code=status.HTTP_201_CREATED,
)
def assign_course_instructor_endpointMB(
    course_id: int,
    assignment_data: CourseInstructorAssignmentSchemaMB,
    current_user: UserModelMB = Depends(
        require_permissionMB(
            "course.assign_instructor",
            scope_type="course",
            scope_id_param="course_id",
        )
    ),
    db: Session = Depends(get_db_sessionMB),
):

    course_service = CourseServiceMB(db)

    assignment = course_service.assign_instructorMB(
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


@router.get(
    "/{course_id}/instructors",
)
def get_course_instructors_endpointMB(
    course_id: int,
    current_user: UserModelMB = Depends(
        require_permissionMB(
            "course.read",
            scope_type="course",
            scope_id_param="course_id",
        )
    ),
    db: Session = Depends(get_db_sessionMB),
):

    course_service = CourseServiceMB(db)

    return course_service.get_course_instructorsMB(course_id)
