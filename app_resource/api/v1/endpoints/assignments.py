
from fastapi import (
    APIRouter,
    Depends,
    Query,
    Response,
    status,
)
from sqlalchemy.orm import Session

from app_resource.api.dependencies import (
    get_current_authenticated_userMB,
    get_db_sessionMB,
)
from app_resource.models.user import UserModelMB
from app_resource.schemas.assignment import (
    AssignmentCreateSchemaMB,
    AssignmentListResponseSchemaMB,
    AssignmentResponseSchemaMB,
    AssignmentUpdateSchemaMB,
)
from app_resource.services.assignment_service import (
    AssignmentServiceMB,
)


router = APIRouter(
    tags=["Assignments"],
)


@router.post(
    "/courses/{course_id}/assignments",
    response_model=AssignmentResponseSchemaMB,
    status_code=status.HTTP_201_CREATED,
)
def create_assignment_endpointMB(
    course_id: int,
    assignment_data: AssignmentCreateSchemaMB,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = AssignmentServiceMB(db)

    return service.create_assignmentMB(
        course_id=course_id,
        assignment_data=assignment_data,
        created_by=current_user.id,
    )


@router.get(
    "/courses/{course_id}/assignments",
    response_model=AssignmentListResponseSchemaMB,
)
def get_course_assignments_endpointMB(
    course_id: int,
    page: int = Query(
        default=1,
        ge=1,
    ),
    page_size: int = Query(
        default=20,
        ge=1,
        le=100,
    ),
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = AssignmentServiceMB(db)

    return service.get_course_assignmentsMB(
        course_id=course_id,
        requesting_user_id=current_user.id,
        page=page,
        page_size=page_size,
    )


@router.get(
    "/assignments/{assignment_id}",
    response_model=AssignmentResponseSchemaMB,
)
def get_assignment_details_endpointMB(
    assignment_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = AssignmentServiceMB(db)

    return service.get_assignment_detailsMB(
        assignment_id=assignment_id,
        requesting_user_id=current_user.id,
    )


@router.put(
    "/assignments/{assignment_id}",
    response_model=AssignmentResponseSchemaMB,
)
def update_assignment_endpointMB(
    assignment_id: int,
    update_data: AssignmentUpdateSchemaMB,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = AssignmentServiceMB(db)

    return service.update_assignmentMB(
        assignment_id=assignment_id,
        update_data=update_data,
        requesting_user_id=current_user.id,
    )


@router.delete(
    "/assignments/{assignment_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_assignment_endpointMB(
    assignment_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = AssignmentServiceMB(db)

    service.delete_assignmentMB(
        assignment_id=assignment_id,
        requesting_user_id=current_user.id,
    )

    return Response(
        status_code=status.HTTP_204_NO_CONTENT
    )


@router.post(
    "/assignments/{assignment_id}/publish",
    response_model=AssignmentResponseSchemaMB,
)
def publish_assignment_endpointMB(
    assignment_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = AssignmentServiceMB(db)

    return service.publish_assignmentMB(
        assignment_id=assignment_id,
        requesting_user_id=current_user.id,
    )


@router.post(
    "/assignments/{assignment_id}/close",
    response_model=AssignmentResponseSchemaMB,
)
def close_assignment_endpointMB(
    assignment_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = AssignmentServiceMB(db)

    return service.close_assignmentMB(
        assignment_id=assignment_id,
        requesting_user_id=current_user.id,
    )
