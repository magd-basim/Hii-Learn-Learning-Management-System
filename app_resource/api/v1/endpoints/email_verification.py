from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app_resource.api.dependencies import (
    get_db_sessionMB,
    get_current_authenticated_userMB,
)
from app_resource.models.user import UserModelMB
from app_resource.schemas.email_verification import (
    EmailVerificationConfirmSchemaMB,
    EmailVerificationResponseSchemaMB,
)
from app_resource.services.email_verification_service import (
    EmailVerificationServiceMB,
)

router = APIRouter(
    prefix="/auth/email-verification",
    tags=["Email Verification"]
)


@router.post(
    "/send",
    response_model=EmailVerificationResponseSchemaMB
)
def send_verification_email_endpointMB(
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB)
):

    service = EmailVerificationServiceMB(db)

    return service.create_email_verification_requestMB(
        current_user
    )


@router.post(
    "/confirm",
    response_model=EmailVerificationResponseSchemaMB
)
def confirm_email_verification_endpointMB(
    token_data: EmailVerificationConfirmSchemaMB,
    db: Session = Depends(get_db_sessionMB)
):

    service = EmailVerificationServiceMB(db)

    return service.verify_user_emailMB(
        token_data.token
    )


@router.post(
    "/resend",
    response_model=EmailVerificationResponseSchemaMB
)
def resend_verification_email_endpointMB(
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB)
):

    service = EmailVerificationServiceMB(db)

    return service.resend_verification_emailMB(
        current_user
    )
