
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app_resource.api.dependencies import (
    get_db_sessionMB,
    get_current_authenticated_userMB,
)
from app_resource.api.ownership_dependencies import (
    require_owner_or_permissionMB,
)
from app_resource.models.user import UserModelMB
from app_resource.schemas.user import (
    UserResponseSchemaMB,
    UserUpdateSchemaMB,
)
from app_resource.schemas.user_profile import (
    UserProfileUpdateSchemaMB,
    UserProfileResponseSchemaMB,
)
from app_resource.services.user_service import UserServiceMB


router = APIRouter(
    prefix="/users",
    tags=["Users"],
)


@router.get(
    "/me",
    response_model=UserResponseSchemaMB,
)
def get_current_user_profileMB(
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
):

    return current_user


@router.put(
    "/me",
    response_model=UserResponseSchemaMB,
)
def update_current_user_profileMB(
    update_data: UserUpdateSchemaMB,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    user_service = UserServiceMB(db)

    return user_service.update_user_detailsMB(
        current_user.id,
        update_data,
    )


@router.put(
    "/me/profile",
    response_model=UserProfileResponseSchemaMB,
)
def update_current_user_extended_profileMB(
    profile_data: UserProfileUpdateSchemaMB,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    user_service = UserServiceMB(db)

    return user_service.update_user_profileMB(
        current_user.id,
        profile_data,
    )


@router.get(
    "/{user_id}",
    response_model=UserResponseSchemaMB,
)
def get_user_by_id_endpointMB(
    user_id: int,
    db: Session = Depends(get_db_sessionMB),
    current_user: UserModelMB = Depends(
        require_owner_or_permissionMB(
            "user_id",
            "user.read",
        )
    ),
):

    user_service = UserServiceMB(db)

    return user_service.get_user_detailsMB(
        user_id
    )
