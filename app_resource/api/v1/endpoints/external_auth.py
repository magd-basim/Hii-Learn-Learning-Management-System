from fastapi import APIRouter, Depends, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app_resource.api.dependencies import (
    get_db_sessionMB,
    get_current_authenticated_userMB,
)

from app_resource.models.user import UserModelMB

from app_resource.schemas.external_auth import (
    ExternalLoginResponseSchemaMB,
    ExternalAccountResponseSchemaMB,
)

from app_resource.services.external_auth_service import (
    ExternalAuthServiceMB,
)


router = APIRouter(
    prefix="/auth",
    tags=["External Authentication"],
)


@router.get("/google/login")
def google_login_endpointMB(
    db: Session = Depends(get_db_sessionMB),
):

    service = ExternalAuthServiceMB(db)

    authorization_url = (
        service.create_google_authorization_urlMB()
    )

    return RedirectResponse(
        url=authorization_url
    )


@router.get("/google/link")
def google_link_endpointMB(
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = ExternalAuthServiceMB(db)

    authorization_url = (
        service.link_google_account_to_userMB(
            current_user.id
        )
    )

    return RedirectResponse(
        url=authorization_url
    )


@router.get(
    "/google/callback",
    response_model=ExternalLoginResponseSchemaMB,
)
def google_callback_endpointMB(
    code: str,
    state: str,
    request: Request,
    db: Session = Depends(get_db_sessionMB),
):

    service = ExternalAuthServiceMB(db)

    device_name = request.headers.get("user-agent")

    ip_address = (
        request.client.host
        if request.client
        else None
    )

    return service.login_with_googleMB(
        authorization_code=code,
        state=state,
        device_name=device_name,
        ip_address=ip_address,
    )


@router.get(
    "/external-accounts",
    response_model=list[ExternalAccountResponseSchemaMB],
)
def get_external_accounts_endpointMB(
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = ExternalAuthServiceMB(db)

    return service.external_repository.get_user_external_accountsMB(
        current_user.id
    )


@router.delete(
    "/external-accounts/{account_id}",
)
def unlink_external_account_endpointMB(
    account_id: int,
    current_user: UserModelMB = Depends(
        get_current_authenticated_userMB
    ),
    db: Session = Depends(get_db_sessionMB),
):

    service = ExternalAuthServiceMB(db)

    return service.unlink_external_accountMB(
        user_id=current_user.id,
        account_id=account_id,
    )