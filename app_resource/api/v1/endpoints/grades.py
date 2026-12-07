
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
from app_resource.schemas.grade import (
    GradeCreateSchemaMB,
    GradeResponseSchemaMB,
    GradeUpdateSchemaMB,
    StudentGradeSummarySchemaMB,
)
from app_resource.services.grading_service import (
    GradingServiceMB,
)


router = APIRouter(
    tags=["Grading"],
)


@router.post(
    "/submissions/{submission_id}/grade",
    response_model=GradeResponseSchemaMB,
    status_code=status.HTTP_201_CREATED,
)
def grade_submission_endpointMB(
    submission_id: int,
    grade_data: GradeCreateSchemaMB,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = GradingServiceMB(db)

    return service.grade_submissionMB(
        submission_id=submission_id,
        grade_data=grade_data,
        graded_by=current_user.id,
    )


@router.put(
    "/grades/{grade_id}",
    response_model=GradeResponseSchemaMB,
)
def update_submission_grade_endpointMB(
    grade_id: int,
    update_data: GradeUpdateSchemaMB,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = GradingServiceMB(db)

    return service.update_submission_gradeMB(
        grade_id=grade_id,
        update_data=update_data,
        requesting_user_id=current_user.id,
    )


@router.get(
    "/submissions/{submission_id}/grade",
    response_model=GradeResponseSchemaMB,
)
def get_submission_grade_endpointMB(
    submission_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = GradingServiceMB(db)

    return service.get_submission_gradeMB(
        submission_id=submission_id,
        requesting_user_id=current_user.id,
    )


@router.get(
    "/courses/{course_id}/grades/me",
    response_model=StudentGradeSummarySchemaMB,
)
def get_student_course_grades_endpointMB(
    course_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = GradingServiceMB(db)

    return service.get_student_course_gradesMB(
        course_id=course_id,
        student_id=current_user.id,
    )


@router.get(
    "/courses/{course_id}/grading-overview",
)
def get_course_grading_overview_endpointMB(
    course_id: int,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = GradingServiceMB(db)

    return service.get_course_grading_overviewMB(
        course_id=course_id,
        requesting_user_id=current_user.id,
        page=page,
        page_size=page_size,
    )
