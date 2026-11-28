from typing import Annotated
from fastapi import Depends
from sqlalchemy.orm import Session
from app_resource.database.database import get_db_sessionMB
from fastapi.security import OAuth2PasswordBearer
from app_resource.services.auth_service import AuthServiceMB
from app_resource.core.exceptions import InvalidTokenErrorMB


oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/v1/auth/login"
)


def get_current_authenticated_userMB(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db_sessionMB)
):

    auth_service = AuthServiceMB(db)

    return auth_service.validate_user_accessMB(token)


DBSessionMB = Annotated[
    Session,
    Depends(get_db_sessionMB)
]
