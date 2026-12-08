from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app_resource.api.dependencies import (
    get_db_sessionMB,
    require_permissionMB,
)
from app_resource.core.exceptions import UserNotFoundErrorMB
from app_resource.models.user import UserModelMB
from app_resource.schemas.role import (
    RoleCreateSchemaMB,
    RoleResponseSchemaMB,
    RoleUpdateSchemaMB,
    UserRoleAssignmentCreateSchemaMB,
    UserRoleAssignmentResponseSchemaMB,
)
from app_resource.services.authorization_service import (
    AuthorizationServiceMB,
)
from app_resource.services.role_service import RoleServiceMB


router = APIRouter(
    prefix="/roles",
    tags=["Role Management"],
)


def require_super_adminMB(
    current_user: UserModelMB,
    db: Session,
):

    authorization_service = AuthorizationServiceMB(db)

    is_super_admin = authorization_service.check_user_roleMB(
        user_id=current_user.id,
        role_code="super_admin",
        scope_type="system",
    )

    if not is_super_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only super_admin can manage system roles",
        )


def is_protected_roleMB(role) -> bool:

    return (
        role.is_system is True
        or role.scope_type == "system"
    )


@router.post(
    "",
    response_model=RoleResponseSchemaMB,
    status_code=status.HTTP_201_CREATED,
)
def create_role_endpointMB(
    role_data: RoleCreateSchemaMB,
    current_user: UserModelMB = Depends(
        require_permissionMB("role.create")
    ),
    db: Session = Depends(get_db_sessionMB),
):

    if role_data.scope_type == "system":
        require_super_adminMB(current_user, db)

    role_service = RoleServiceMB(db)

    return role_service.create_roleMB(role_data)


@router.get(
    "",
    response_model=list[RoleResponseSchemaMB],
)
def get_all_roles_endpointMB(
    scope_type: str | None = Query(
        default=None,
        pattern=r"^(system|course)$",
    ),
    active_only: bool = False,
    current_user: UserModelMB = Depends(
        require_permissionMB("role.read")
    ),
    db: Session = Depends(get_db_sessionMB),
):

    role_service = RoleServiceMB(db)

    return role_service.get_rolesMB(
        scope_type=scope_type,
        active_only=active_only,
    )


@router.get(
    "/{role_id}",
    response_model=RoleResponseSchemaMB,
)
def get_role_details_endpointMB(
    role_id: int,
    current_user: UserModelMB = Depends(
        require_permissionMB("role.read")
    ),
    db: Session = Depends(get_db_sessionMB),
):

    role_service = RoleServiceMB(db)

    return role_service.get_roleMB(role_id)


@router.put(
    "/{role_id}",
    response_model=RoleResponseSchemaMB,
)
def update_role_endpointMB(
    role_id: int,
    update_data: RoleUpdateSchemaMB,
    current_user: UserModelMB = Depends(
        require_permissionMB("role.update")
    ),
    db: Session = Depends(get_db_sessionMB),
):

    role_service = RoleServiceMB(db)

    role = role_service.get_roleMB(role_id)

    if is_protected_roleMB(role):
        require_super_adminMB(current_user, db)

    if (
        role.code == "super_admin"
        and update_data.is_active is False
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="The super_admin role cannot be deactivated",
        )

    return role_service.update_roleMB(
        role_id=role_id,
        update_data=update_data,
    )


@router.delete(
    "/{role_id}",
)
def delete_role_endpointMB(
    role_id: int,
    current_user: UserModelMB = Depends(
        require_permissionMB("role.delete")
    ),
    db: Session = Depends(get_db_sessionMB),
):

    role_service = RoleServiceMB(db)

    role = role_service.get_roleMB(role_id)

    if role.is_system:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Built-in system roles cannot be deleted",
        )

    if role.scope_type == "system":
        require_super_adminMB(current_user, db)

    role_service.delete_roleMB(role_id)

    return {
        "message": "Role deleted successfully",
    }


@router.post(
    "/assign",
    response_model=UserRoleAssignmentResponseSchemaMB,
    status_code=status.HTTP_201_CREATED,
)
def assign_role_endpointMB(
    assignment_data: UserRoleAssignmentCreateSchemaMB,
    current_user: UserModelMB = Depends(
        require_permissionMB("role.assign")
    ),
    db: Session = Depends(get_db_sessionMB),
):

    role_service = RoleServiceMB(db)

    role = role_service.get_roleMB(
        assignment_data.role_id
    )

    # System-scoped roles such as admin and super_admin
    # can only be assigned by super_admin.
    # Default course roles can still be assigned by admin.
    if role.scope_type == "system":
        require_super_adminMB(current_user, db)

    return role_service.assign_role_to_userMB(
        assignment_data=assignment_data,
        assigned_by_user_id=current_user.id,
    )


@router.delete(
    "/assignments/{assignment_id}",
)
def remove_role_assignment_endpointMB(
    assignment_id: int,
    user_id: int = Query(gt=0),
    current_user: UserModelMB = Depends(
        require_permissionMB("role.assign")
    ),
    db: Session = Depends(get_db_sessionMB),
):

    role_service = RoleServiceMB(db)

    assignments = role_service.get_user_rolesMB(
        user_id=user_id,
        active_only=False,
    )

    assignment = next(
        (
            item
            for item in assignments
            if item.id == assignment_id
        ),
        None,
    )

    if not assignment:
        raise UserNotFoundErrorMB(
            "User role assignment not found"
        )

    if (
        assignment.role
        and assignment.role.scope_type == "system"
    ):
        require_super_adminMB(current_user, db)

    role_service.revoke_user_roleMB(
        assignment_id=assignment_id,
        user_id=user_id,
    )

    return {
        "message": "Role assignment revoked successfully",
    }

@router.get(
    "/users/{user_id}/assignments",
    response_model=list[UserRoleAssignmentResponseSchemaMB],
)
def get_user_role_assignments_endpointMB(
    user_id: int,
    scope_type: str | None = Query(
        default=None,
        pattern=r"^(system|course)$",
    ),
    scope_id: int | None = Query(
        default=None,
        gt=0,
    ),
    active_only: bool = False,
    current_user: UserModelMB = Depends(
        require_permissionMB("role.read")
    ),
    db: Session = Depends(get_db_sessionMB),
):
    role_service = RoleServiceMB(db)

    try:
        return role_service.get_user_rolesMB(
            user_id=user_id,
            scope_type=scope_type,
            scope_id=scope_id,
            active_only=active_only,
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )
