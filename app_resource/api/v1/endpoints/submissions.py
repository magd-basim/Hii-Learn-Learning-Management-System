
from fastapi import (
    APIRouter,
    Depends,
    Query,
    status,
)
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app_resource.api.dependencies import (
    get_current_authenticated_userMB,
    get_db_sessionMB,
)
from app_resource.models.user import UserModelMB
from app_resource.schemas.submission import (
    SubmissionCreateSchemaMB,
    SubmissionListResponseSchemaMB,
    SubmissionResponseSchemaMB,
    SubmissionUpdateSchemaMB,
)
from app_resource.services.submission_service import (
    SubmissionServiceMB,
)


router = APIRouter(
    tags=["Submissions"],
)


@router.post(
    "/assignments/{assignment_id}/submissions",
    response_model=SubmissionResponseSchemaMB,
    status_code=status.HTTP_201_CREATED,
)
def submit_assignment_endpointMB(
    assignment_id: int,
    submission_data: SubmissionCreateSchemaMB,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = SubmissionServiceMB(db)

    return service.submit_assignmentMB(
        assignment_id=assignment_id,
        submission_data=submission_data,
        student_id=current_user.id,
    )


@router.get(
    "/assignments/{assignment_id}/submissions/me",
    response_model=SubmissionListResponseSchemaMB,
)
def get_student_assignment_submissions_endpointMB(
    assignment_id: int,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = SubmissionServiceMB(db)

    return service.get_student_submissionsMB(
        assignment_id=assignment_id,
        student_id=current_user.id,
        page=page,
        page_size=page_size,
    )


@router.get(
    "/assignments/{assignment_id}/submissions",
    response_model=SubmissionListResponseSchemaMB,
)
def get_assignment_submissions_endpointMB(
    assignment_id: int,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = SubmissionServiceMB(db)

    return service.get_assignment_submissionsMB(
        assignment_id=assignment_id,
        requesting_user_id=current_user.id,
        page=page,
        page_size=page_size,
    )


@router.get(
    "/submissions/{submission_id}",
    response_model=SubmissionResponseSchemaMB,
)
def get_submission_details_endpointMB(
    submission_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = SubmissionServiceMB(db)

    return service.get_submission_detailsMB(
        submission_id=submission_id,
        requesting_user_id=current_user.id,
    )


@router.put(
    "/submissions/{submission_id}",
    response_model=SubmissionResponseSchemaMB,
)
def update_submission_endpointMB(
    submission_id: int,
    update_data: SubmissionUpdateSchemaMB,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = SubmissionServiceMB(db)

    return service.update_submissionMB(
        submission_id=submission_id,
        update_data=update_data,
        requesting_user_id=current_user.id,
    )


@router.get(
    "/submissions/{submission_id}/attempts",
    response_model=SubmissionListResponseSchemaMB,
)
def get_submission_attempts_endpointMB(
    submission_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = SubmissionServiceMB(db)

    return service.get_submission_attemptsMB(
        submission_id=submission_id,
        requesting_user_id=current_user.id,
    )


@router.get(
    "/submissions/{submission_id}/files/{file_id}/download",
)
def download_submission_file_endpointMB(
    submission_id: int,
    file_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = SubmissionServiceMB(db)

    stored_file, file_path = (
        service.get_submission_file_for_downloadMB(
            submission_id=submission_id,
            file_id=file_id,
            requesting_user_id=current_user.id,
        )
    )

    return FileResponse(
        path=file_path,
        filename=stored_file.original_name,
        media_type=stored_file.mime_type,
        content_disposition_type="attachment",
    )
