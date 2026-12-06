
from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app_resource.api.dependencies import (
    get_current_authenticated_userMB,
    get_db_sessionMB,
)
from app_resource.models.user import UserModelMB
from app_resource.services.authorization_service import (
    AuthorizationServiceMB,
)
from app_resource.services.ownership_service import (
    OwnershipServiceMB,
)


def get_resource_owner_id_from_requestMB(
    request: Request,
    owner_id_param: str,
) -> int:

    raw_owner_id = request.path_params.get(
        owner_id_param
    )

    if raw_owner_id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Resource owner ID is missing",
        )

    try:
        resource_owner_id = int(raw_owner_id)

    except (ValueError, TypeError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid resource owner ID",
        )

    if resource_owner_id <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid resource owner ID",
        )

    return resource_owner_id


def require_resource_ownerMB(owner_id_param: str):

    if not owner_id_param:
        raise ValueError(
            "Owner ID parameter is required"
        )

    def resource_owner_dependencyMB(
        request: Request,
        current_user: UserModelMB = Depends(
            get_current_authenticated_userMB
        ),
    ):

        resource_owner_id = get_resource_owner_id_from_requestMB(
            request,
            owner_id_param,
        )

        ownership_service = OwnershipServiceMB()

        is_owner = ownership_service.ensure_resource_ownerMB(
            current_user_id=current_user.id,
            resource_owner_id=resource_owner_id,
        )

        if not is_owner:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not own this resource",
            )

        return current_user

    return resource_owner_dependencyMB


def require_owner_or_permissionMB(
    owner_id_param: str,
    permission_code: str,
):

    if not owner_id_param:
        raise ValueError(
            "Owner ID parameter is required"
        )

    if not permission_code:
        raise ValueError(
            "Permission code is required"
        )

    def owner_or_permission_dependencyMB(
        request: Request,
        current_user: UserModelMB = Depends(
            get_current_authenticated_userMB
        ),
        db: Session = Depends(get_db_sessionMB),
    ):

        resource_owner_id = get_resource_owner_id_from_requestMB(
            request,
            owner_id_param,
        )

        authorization_service = AuthorizationServiceMB(db)

        permission = (
            authorization_service.permission_repository
            .get_permission_by_codeMB(permission_code)
        )

        if permission:

            is_denied = (
                authorization_service.denial_repository
                .check_permission_denialMB(
                    user_id=current_user.id,
                    permission_id=permission.id,
                    scope_type="system",
                )
            )

            if is_denied:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You do not own this resource",
                )

        ownership_service = OwnershipServiceMB()

        is_owner = ownership_service.ensure_resource_ownerMB(
            current_user_id=current_user.id,
            resource_owner_id=resource_owner_id,
        )

        if is_owner:
            return current_user

        has_permission = authorization_service.check_user_permissionMB(
            user_id=current_user.id,
            permission_code=permission_code,
            scope_type="system",
        )

        if not has_permission:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not own this resource",
            )

        return current_user

    return owner_or_permission_dependencyMB
