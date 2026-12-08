
from fastapi import (
    APIRouter,
    Depends,
    Query,
    HTTPException,
    status,
)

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

from app_resource.schemas.advanced_authorization import (
    UserPermissionGrantSchemaMB,
    UserPermissionResponseSchemaMB,
    PermissionDenialCreateSchemaMB,
    PermissionDenialResponseSchemaMB,
)

from app_resource.services.authorization_service import (
    AuthorizationServiceMB,
)

from app_resource.services.permission_service import (
    PermissionServiceMB,
)

from app_resource.services.role_service import (
    RoleServiceMB,
)

from app_resource.services.user_permission_service import (
    UserPermissionServiceMB,
)

from app_resource.services.permission_denial_service import (
    PermissionDenialServiceMB,
)


router = APIRouter(
    tags=["Permission Management"],
)


def require_super_admin_for_system_roleMB(
    current_user: UserModelMB,
    role,
    db: Session,
):

    is_system_role = (
        role.is_system is True
        or role.scope_type == "system"
    )

    if not is_system_role:
        return

    authorization_service = AuthorizationServiceMB(db)

    is_super_admin = authorization_service.check_user_roleMB(
        user_id=current_user.id,
        role_code="super_admin",
        scope_type="system",
    )

    if not is_super_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=(
                "Only super_admin can modify permissions "
                "of system roles"
            ),
        )


def require_super_admin_for_system_scopeMB(
    current_user: UserModelMB,
    scope_type: str,
    db: Session,
):

    if scope_type != "system":
        return

    authorization_service = AuthorizationServiceMB(db)

    is_super_admin = authorization_service.check_user_roleMB(
        user_id=current_user.id,
        role_code="super_admin",
        scope_type="system",
    )

    if not is_super_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=(
                "Only super_admin can manage "
                "system-scoped permissions"
            ),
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
    status_code=status.HTTP_201_CREATED,
)
def assign_permission_to_role_endpointMB(
    role_id: int,
    permission_id: int = Query(gt=0),
    current_user: UserModelMB = Depends(
        require_permissionMB("permission.assign")
    ),
    db: Session = Depends(get_db_sessionMB),
):

    role_service = RoleServiceMB(db)

    role = role_service.get_roleMB(role_id)

    require_super_admin_for_system_roleMB(
        current_user=current_user,
        role=role,
        db=db,
    )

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

    role_service = RoleServiceMB(db)

    role = role_service.get_roleMB(role_id)

    require_super_admin_for_system_roleMB(
        current_user=current_user,
        role=role,
        db=db,
    )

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

    try:

        return authorization_service.get_user_effective_permissionsMB(
            user_id=current_user.id,
            scope_type=scope_type,
            scope_id=scope_id,
        )

    except ValueError:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid authorization scope",
        )


# Direct Permission Assignment


@router.post(
    "/permissions/direct",
    response_model=UserPermissionResponseSchemaMB,
    status_code=status.HTTP_201_CREATED,
)
def grant_direct_user_permission_endpointMB(
    grant_data: UserPermissionGrantSchemaMB,
    current_user: UserModelMB = Depends(
        require_permissionMB("permission.assign")
    ),
    db: Session = Depends(get_db_sessionMB),
):

    require_super_admin_for_system_scopeMB(
        current_user=current_user,
        scope_type=grant_data.scope_type,
        db=db,
    )

    user_permission_service = UserPermissionServiceMB(db)

    return user_permission_service.grant_permission_to_userMB(
        user_id=grant_data.user_id,
        permission_id=grant_data.permission_id,
        scope_type=grant_data.scope_type,
        scope_id=grant_data.scope_id,
        granted_by=current_user.id,
        expires_at=grant_data.expires_at,
        grant_reason=grant_data.grant_reason,
    )


@router.get(
    "/permissions/users/{user_id}/direct",
    response_model=list[UserPermissionResponseSchemaMB],
)
def get_user_direct_permissions_endpointMB(
    user_id: int,
    active_only: bool = True,
    current_user: UserModelMB = Depends(
        require_permissionMB("permission.read")
    ),
    db: Session = Depends(get_db_sessionMB),
):

    user_permission_service = UserPermissionServiceMB(db)

    return user_permission_service.get_user_direct_permissionsMB(
        user_id=user_id,
        active_only=active_only,
    )


@router.delete(
    "/permissions/users/{user_id}/direct/{permission_id}",
)
def revoke_direct_user_permission_endpointMB(
    user_id: int,
    permission_id: int,
    scope_type: str = Query(
        pattern=r"^(system|course)$"
    ),
    scope_id: int | None = Query(
        default=None,
        gt=0,
    ),
    current_user: UserModelMB = Depends(
        require_permissionMB("permission.remove")
    ),
    db: Session = Depends(get_db_sessionMB),
):

    require_super_admin_for_system_scopeMB(
        current_user=current_user,
        scope_type=scope_type,
        db=db,
    )

    user_permission_service = UserPermissionServiceMB(db)

    user_permission_service.revoke_user_permissionMB(
        user_id=user_id,
        permission_id=permission_id,
        scope_type=scope_type,
        scope_id=scope_id,
    )

    return {
        "message": "Direct user permission revoked successfully",
    }


# Permission Denial Management


@router.post(
    "/permissions/denials",
    response_model=PermissionDenialResponseSchemaMB,
    status_code=status.HTTP_201_CREATED,
)
def create_permission_denial_endpointMB(
    denial_data: PermissionDenialCreateSchemaMB,
    current_user: UserModelMB = Depends(
        require_permissionMB("permission.assign")
    ),
    db: Session = Depends(get_db_sessionMB),
):

    require_super_admin_for_system_scopeMB(
        current_user=current_user,
        scope_type=denial_data.scope_type,
        db=db,
    )

    denial_service = PermissionDenialServiceMB(db)

    return denial_service.create_permission_denialMB(
        user_id=denial_data.user_id,
        permission_id=denial_data.permission_id,
        scope_type=denial_data.scope_type,
        scope_id=denial_data.scope_id,
        reason=denial_data.reason,
        created_by=current_user.id,
        expires_at=denial_data.expires_at,
    )


@router.delete(
    "/permissions/denials/{user_id}/{permission_id}",
)
def remove_permission_denial_endpointMB(
    user_id: int,
    permission_id: int,
    scope_type: str = Query(
        pattern=r"^(system|course)$"
    ),
    scope_id: int | None = Query(
        default=None,
        gt=0,
    ),
    current_user: UserModelMB = Depends(
        require_permissionMB("permission.remove")
    ),
    db: Session = Depends(get_db_sessionMB),
):

    require_super_admin_for_system_scopeMB(
        current_user=current_user,
        scope_type=scope_type,
        db=db,
    )

    denial_service = PermissionDenialServiceMB(db)

    denial_service.remove_permission_denialMB(
        user_id=user_id,
        permission_id=permission_id,
        scope_type=scope_type,
        scope_id=scope_id,
    )

    return {
        "message": "Permission denial removed successfully",
    }


@router.get(
    "/permissions/users/{user_id}/effective",
    response_model=list[EffectivePermissionResponseSchemaMB],
)
def get_user_effective_permissions_endpointMB(
    user_id: int,
    scope_type: str = Query(
        default="system",
        pattern=r"^(system|course)$",
    ),
    scope_id: int | None = Query(
        default=None,
        gt=0,
    ),
    current_user: UserModelMB = Depends(
        require_permissionMB("permission.read")
    ),
    db: Session = Depends(get_db_sessionMB),
):
    authorization_service = AuthorizationServiceMB(db)

    try:
        return authorization_service.get_user_effective_permissionsMB(
            user_id=user_id,
            scope_type=scope_type,
            scope_id=scope_id,
        )
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid authorization scope",
        )
