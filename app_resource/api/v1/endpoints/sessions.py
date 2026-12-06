
from fastapi import (
    APIRouter,
    Depends,
    Request,
    HTTPException,
    status,
)

from sqlalchemy.orm import Session

from app_resource.api.dependencies import (
    get_db_sessionMB,
    get_current_authenticated_userMB,
)

from app_resource.core.security import decode_access_tokenMB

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


def get_current_session_keyMB(
    request: Request,
    current_user: UserModelMB,
):

    authorization_header = request.headers.get(
        "Authorization"
    )

    if not authorization_header:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication token is required",
        )

    try:

        scheme, token = authorization_header.split(" ", 1)

        if scheme.lower() != "bearer":
            raise ValueError("Invalid authorization scheme")

        payload = decode_access_tokenMB(token)

        if payload.get("type") != "access":
            raise ValueError("Access token required")

        if str(payload.get("sub")) != str(current_user.id):
            raise ValueError("Token subject mismatch")

        session_key = payload.get("sid")

        if not session_key:
            raise ValueError("Session identifier is missing")

        return session_key

    except Exception:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token",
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


@router.get(
    "/{session_key}",
    response_model=UserSessionResponseSchemaMB,
)
def get_user_session_details_endpointMB(
    session_key: str,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    session_service = SessionServiceMB(db)

    return session_service.get_current_user_session_detailsMB(
        user_id=current_user.id,
        session_key=session_key,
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


@router.post(
    "/revoke-others",
    response_model=SessionActionResponseSchemaMB,
)
def revoke_other_user_sessions_endpointMB(
    request: Request,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    current_session_key = get_current_session_keyMB(
        request,
        current_user,
    )

    session_service = SessionServiceMB(db)

    revoked_count = session_service.revoke_other_user_sessionsMB(
        user_id=current_user.id,
        current_session_key=current_session_key,
    )

    return {
        "message": "Other sessions revoked successfully",
        "revoked_count": revoked_count,
    }
