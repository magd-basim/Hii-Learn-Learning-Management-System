
from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app_resource.api.dependencies import (
    get_db_sessionMB,
    get_current_authenticated_userMB,
)
from app_resource.schemas.auth import (
    UserRegisterSchemaMB,
    UserLoginSchemaMB,
    TokenResponseSchemaMB,
    TwoFactorLoginChallengeResponseSchemaMB,
    TwoFactorLoginVerifySchemaMB,
    RefreshTokenRequestSchemaMB,
    LogoutResponseSchemaMB,
    UserAuthResponseSchemaMB,
)
from app_resource.services.auth_service import AuthServiceMB
from app_resource.models.user import UserModelMB


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post(
    "/register",
    response_model=UserAuthResponseSchemaMB,
    status_code=201
)
def register_user_endpointMB(
    user_data: UserRegisterSchemaMB,
    db: Session = Depends(get_db_sessionMB)
):

    auth_service = AuthServiceMB(db)

    return auth_service.register_userMB(user_data)


@router.post(
    "/login",
    response_model=(
        TokenResponseSchemaMB
        | TwoFactorLoginChallengeResponseSchemaMB
    )
)
def login_user_endpointMB(
    user_data: UserLoginSchemaMB,
    request: Request,
    db: Session = Depends(get_db_sessionMB)
):

    auth_service = AuthServiceMB(db)

    device_name = request.headers.get("user-agent")
    ip_address = request.client.host if request.client else None

    return auth_service.login_userMB(
        email=user_data.email,
        password=user_data.password,
        device_name=device_name,
        ip_address=ip_address
    )


@router.post(
    "/login/verify-two-factor",
    response_model=TokenResponseSchemaMB,
)
def verify_two_factor_login_endpointMB(
    verification_data: TwoFactorLoginVerifySchemaMB,
    request: Request,
    db: Session = Depends(get_db_sessionMB),
):

    auth_service = AuthServiceMB(db)

    device_name = request.headers.get("user-agent")
    ip_address = request.client.host if request.client else None

    return auth_service.verify_two_factor_login_challengeMB(
        challenge_token=verification_data.challenge_token,
        code=verification_data.code,
        recovery_code=verification_data.recovery_code,
        device_name=device_name,
        ip_address=ip_address,
    )


@router.post(
    "/refresh",
    response_model=TokenResponseSchemaMB
)
def refresh_access_token_endpointMB(
    token_data: RefreshTokenRequestSchemaMB,
    db: Session = Depends(get_db_sessionMB)
):

    auth_service = AuthServiceMB(db)

    return auth_service.refresh_user_access_tokenMB(
        token_data.refresh_token
    )


@router.post(
    "/logout",
    response_model=LogoutResponseSchemaMB
)
def logout_user_endpointMB(
    token_data: RefreshTokenRequestSchemaMB,
    db: Session = Depends(get_db_sessionMB)
):

    auth_service = AuthServiceMB(db)

    auth_service.logout_userMB(
        token_data.refresh_token
    )

    return {
        "message": "Successfully logged out"
    }


@router.post(
    "/logout-all",
    response_model=LogoutResponseSchemaMB
)
def logout_all_sessions_endpointMB(
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB)
):

    auth_service = AuthServiceMB(db)

    auth_service.logout_all_user_sessionsMB(
        current_user.id
    )

    return {
        "message": "All sessions have been logged out"
    }
