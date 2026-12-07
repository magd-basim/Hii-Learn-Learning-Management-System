
from fastapi import (
    APIRouter,
    Depends,
    Query,
)
from sqlalchemy.orm import Session

from app_resource.api.dependencies import (
    get_current_authenticated_userMB,
    get_db_sessionMB,
)
from app_resource.models.user import UserModelMB
from app_resource.schemas.learning_progress import (
    CourseProgressResponseSchemaMB,
    LessonProgressResponseSchemaMB,
)
from app_resource.services.learning_progress_service import (
    LearningProgressServiceMB,
)


router = APIRouter(
    tags=["Learning Progress"],
)


@router.post(
    "/lessons/{lesson_id}/access",
    response_model=LessonProgressResponseSchemaMB,
)
def record_lesson_access_endpointMB(
    lesson_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = LearningProgressServiceMB(db)

    return service.record_lesson_accessMB(
        lesson_id=lesson_id,
        student_id=current_user.id,
    )


@router.post(
    "/lessons/{lesson_id}/complete",
    response_model=LessonProgressResponseSchemaMB,
)
def mark_lesson_as_completed_endpointMB(
    lesson_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = LearningProgressServiceMB(db)

    return service.mark_lesson_as_completedMB(
        lesson_id=lesson_id,
        student_id=current_user.id,
    )


@router.post(
    "/lessons/{lesson_id}/incomplete",
    response_model=LessonProgressResponseSchemaMB,
)
def mark_lesson_as_incomplete_endpointMB(
    lesson_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = LearningProgressServiceMB(db)

    return service.mark_lesson_as_incompleteMB(
        lesson_id=lesson_id,
        student_id=current_user.id,
    )


@router.get(
    "/courses/{course_id}/progress/me",
    response_model=CourseProgressResponseSchemaMB,
)
def get_student_course_progress_endpointMB(
    course_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = LearningProgressServiceMB(db)

    return service.get_student_course_progressMB(
        course_id=course_id,
        student_id=current_user.id,
    )


@router.get(
    "/users/me/learning-overview",
    response_model=list[CourseProgressResponseSchemaMB],
)
def get_student_learning_overview_endpointMB(
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = LearningProgressServiceMB(db)

    return service.get_student_learning_overviewMB(
        student_id=current_user.id,
    )


@router.get(
    "/courses/{course_id}/students/progress",
)
def get_course_student_progress_endpointMB(
    course_id: int,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = LearningProgressServiceMB(db)

    return service.get_course_student_progressMB(
        course_id=course_id,
        requesting_user_id=current_user.id,
        page=page,
        page_size=page_size,
    )
