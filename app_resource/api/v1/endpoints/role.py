from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app_resource.api.dependencies import (
    get_db_sessionMB,
    get_current_authenticated_userMB,
    require_permissionMB,
)
from app_resource.models.user import UserModelMB
from app_resource.schemas.permission import (
    PermissionResponseSchemaMB,
    EffectivePermissionResponseSchemaMB,
)
from app_resource.services.authorization_service import (
    AuthorizationServiceMB,
)
from app_resource.services.permission_service import PermissionServiceMB


router = APIRouter(
    tags=["Permission Management"],
)


@router.get(
    "/permissions",
    response_model=list[PermissionResponseSchemaMB],
)
def get_all_permissions_endpointMB(
    active_only: bool = False,
    current_user: UserModelMB = Depends(
        require_permissionMB("permission.read")
    ),
    db: Session = Depends(get_db_sessionMB),
):

    permission_service = PermissionServiceMB(db)

    return permission_service.get_permissionsMB(
        active_only=active_only,
    )


@router.get(
    "/permissions/{permission_id}",
    response_model=PermissionResponseSchemaMB,
)
def get_permission_details_endpointMB(
    permission_id: int,
    current_user: UserModelMB = Depends(
        require_permissionMB("permission.read")
    ),
    db: Session = Depends(get_db_sessionMB),
):

    permission_service = PermissionServiceMB(db)

    return permission_service.get_permissionMB(
        permission_id
    )


@router.post(
    "/roles/{role_id}/permissions",
    status_code=201,
)
def assign_permission_to_role_endpointMB(
    role_id: int,
    permission_id: int = Query(gt=0),
    current_user: UserModelMB = Depends(
        require_permissionMB("permission.assign")
    ),
    db: Session = Depends(get_db_sessionMB),
):

    permission_service = PermissionServiceMB(db)

    permission_service.assign_permission_to_roleMB(
        role_id=role_id,
        permission_id=permission_id,
    )

    return {
        "message": "Permission assigned to role successfully",
    }


@router.delete(
    "/roles/{role_id}/permissions/{permission_id}",
)
def remove_permission_from_role_endpointMB(
    role_id: int,
    permission_id: int,
    current_user: UserModelMB = Depends(
        require_permissionMB("permission.remove")
    ),
    db: Session = Depends(get_db_sessionMB),
):

    permission_service = PermissionServiceMB(db)

    permission_service.remove_permission_from_roleMB(
        role_id=role_id,
        permission_id=permission_id,
    )

    return {
        "message": "Permission removed from role successfully",
    }


@router.get(
    "/users/me/permissions",
    response_model=list[EffectivePermissionResponseSchemaMB],
)
def get_current_user_permissions_endpointMB(
    scope_type: str = Query(
        default="system",
        pattern=r"^(system|course)$",
    ),
    scope_id: int | None = Query(
        default=None,
        gt=0,
    ),
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    authorization_service = AuthorizationServiceMB(db)

    return authorization_service.get_user_effective_permissionsMB(
        user_id=current_user.id,
        scope_type=scope_type,
        scope_id=scope_id,
    )