from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app_resource.api.dependencies import (
    get_db_sessionMB,
    get_current_authenticated_userMB,
)
from app_resource.models.user import UserModelMB
from app_resource.schemas.password_reset import (
    PasswordResetRequestSchemaMB,
    PasswordResetConfirmSchemaMB,
    PasswordChangeSchemaMB,
    PasswordResetResponseSchemaMB,
)
from app_resource.services.password_reset_service import (
    PasswordResetServiceMB,
)


router = APIRouter(
    prefix="/auth/password",
    tags=["Password Recovery"]
)


@router.post(
    "/forgot",
    response_model=PasswordResetResponseSchemaMB
)
def request_password_reset_endpointMB(
    request_data: PasswordResetRequestSchemaMB,
    db: Session = Depends(get_db_sessionMB)
):

    service = PasswordResetServiceMB(db)

    return service.request_password_resetMB(
        request_data.email
    )


@router.post(
    "/reset",
    response_model=PasswordResetResponseSchemaMB
)
def reset_password_endpointMB(
    request_data: PasswordResetConfirmSchemaMB,
    db: Session = Depends(get_db_sessionMB)
):

    service = PasswordResetServiceMB(db)

    return service.reset_user_passwordMB(
        token=request_data.token,
        new_password=request_data.new_password
    )


@router.post(
    "/change",
    response_model=PasswordResetResponseSchemaMB
)
def change_password_endpointMB(
    request_data: PasswordChangeSchemaMB,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB)
):

    service = PasswordResetServiceMB(db)

    return service.change_authenticated_user_passwordMB(
        user_id=current_user.id,
        current_password=request_data.current_password,
        new_password=request_data.new_password
    )
