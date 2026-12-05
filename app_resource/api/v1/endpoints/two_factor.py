
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app_resource.api.dependencies import (
    get_db_sessionMB,
    get_current_authenticated_userMB,
)

from app_resource.models.user import UserModelMB

from app_resource.schemas.two_factor import (
    TwoFactorCodeRequestSchemaMB,
)

from app_resource.services.two_factor_service import (
    TwoFactorServiceMB,
)


router = APIRouter(
    prefix="/two-factor",
    tags=["Two-Factor Authentication"],
)


@router.get("/status")
def get_two_factor_status_endpointMB(
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = TwoFactorServiceMB(db)

    record = service.two_factor_repository.get_user_two_factorMB(
        current_user.id
    )

    return {
        "is_enabled": bool(record and record.is_enabled),
        "method": record.method if record else None,
    }


@router.post("/setup/totp")
def setup_totp_endpointMB(
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = TwoFactorServiceMB(db)

    return service.generate_totp_setupMB(
        current_user
    )


@router.post("/setup/email")
def setup_email_endpointMB(
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = TwoFactorServiceMB(db)

    return service.begin_email_setupMB(
        current_user
    )


@router.post("/enable")
def enable_two_factor_endpointMB(
    code_data: TwoFactorCodeRequestSchemaMB,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = TwoFactorServiceMB(db)

    return service.enable_two_factorMB(
        user=current_user,
        verification_code=code_data.code,
    )


@router.post("/disable/request-code")
def request_disable_code_endpointMB(
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = TwoFactorServiceMB(db)

    return service.begin_disable_email_setupMB(
        current_user
    )


@router.post("/disable")
def disable_two_factor_endpointMB(
    code_data: TwoFactorCodeRequestSchemaMB,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = TwoFactorServiceMB(db)

    return service.disable_two_factorMB(
        user=current_user,
        verification_code=code_data.code,
    )


@router.post("/recovery-codes/regenerate")
def regenerate_recovery_codes_endpointMB(
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = TwoFactorServiceMB(db)

    return service.regenerate_recovery_codesMB(
        current_user
    )
