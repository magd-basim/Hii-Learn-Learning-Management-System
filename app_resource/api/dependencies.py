from typing import Annotated
from fastapi import Depends
from sqlalchemy.orm import Session
from app_resource.database.database import get_db_sessionMB
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app_resource.services.auth_service import AuthServiceMB


bearer_scheme = HTTPBearer()


def get_current_authenticated_userMB(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db_sessionMB)
):

    auth_service = AuthServiceMB(db)

    return auth_service.validate_user_accessMB(credentials.credentials)


DBSessionMB = Annotated[Session, Depends(get_db_sessionMB)]