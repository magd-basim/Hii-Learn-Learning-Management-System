from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app_resource.api.dependencies import (
    get_db_sessionMB,
    get_current_authenticated_userMB,
)
from app_resource.models.user import UserModelMB
from app_resource.schemas.session import (
    UserSessionResponseSchemaMB,
    SessionActionResponseSchemaMB,
)
from app_resource.services.session_service import SessionServiceMB


router = APIRouter(
    prefix="/auth/sessions",
    tags=["User Sessions"],
)


@router.get(
    "",
    response_model=list[UserSessionResponseSchemaMB],
)
def get_user_sessions_endpointMB(
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    session_service = SessionServiceMB(db)

    return session_service.get_user_sessionsMB(
        current_user.id
    )


@router.delete(
    "/{session_key}",
    response_model=SessionActionResponseSchemaMB,
)
def revoke_user_session_endpointMB(
    session_key: str,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    session_service = SessionServiceMB(db)

    session_service.revoke_user_sessionMB(
        user_id=current_user.id,
        session_key=session_key,
    )

    return {
        "message": "Session revoked successfully"
    }