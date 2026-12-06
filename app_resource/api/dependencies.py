from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials,
)
from sqlalchemy.orm import Session

from app_resource.database.database import get_db_sessionMB
from app_resource.models.user import UserModelMB
from app_resource.services.auth_service import AuthServiceMB
from app_resource.services.authorization_service import (
    AuthorizationServiceMB,
)


bearer_scheme = HTTPBearer()


def get_current_authenticated_userMB(
    request: Request,
    credentials: HTTPAuthorizationCredentials = Depends(
        bearer_scheme
    ),
    db: Session = Depends(get_db_sessionMB),
) -> UserModelMB:

    auth_service = AuthServiceMB(db)

    current_user = auth_service.validate_user_accessMB(
        credentials.credentials
    )

    request.state.audit_user_id = current_user.id

    return current_user


def require_permissionMB(
    permission_code: str,
    scope_type: str = "system",
    scope_id_param: str | None = None,
):

    if scope_type not in ("system", "course"):
        raise ValueError("Invalid authorization scope type")

    if not permission_code:
        raise ValueError("Permission code is required")

    if scope_type == "system" and scope_id_param is not None:
        raise ValueError(
            "System authorization cannot use a scope ID parameter"
        )

    if scope_type == "course" and not scope_id_param:
        raise ValueError(
            "Course authorization requires a scope ID parameter"
        )

    def permission_dependencyMB(
        request: Request,
        current_user: UserModelMB = Depends(
            get_current_authenticated_userMB
        ),
        db: Session = Depends(get_db_sessionMB),
    ):

        scope_id = None

        if scope_id_param:

            raw_scope_id = request.path_params.get(
                scope_id_param
            )

            if raw_scope_id is None:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Authorization scope ID is missing",
                )

            try:
                scope_id = int(raw_scope_id)

            except (ValueError, TypeError):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid authorization scope ID",
                )

            if scope_id <= 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid authorization scope ID",
                )

        authorization_service = AuthorizationServiceMB(db)

        try:
            allowed = authorization_service.check_user_permissionMB(
                user_id=current_user.id,
                permission_code=permission_code,
                scope_type=scope_type,
                scope_id=scope_id,
            )

        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid authorization scope",
            )

        if not allowed:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to perform this action",
            )

        return current_user

    return permission_dependencyMB


DBSessionMB = Annotated[
    Session,
    Depends(get_db_sessionMB),
]