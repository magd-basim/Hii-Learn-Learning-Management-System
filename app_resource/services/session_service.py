import uuid

from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app_resource.core.config import settings
from app_resource.core.exceptions import (
    UserNotFoundErrorMB,
)
from app_resource.repositories.session_repository import (
    SessionRepositoryMB,
)
from app_resource.repositories.auth_repository import (
    AuthRepositoryMB,
)


class SessionServiceMB:

    def __init__(self, db: Session):
        self.db = db
        self.session_repository = SessionRepositoryMB(db)
        self.auth_repository = AuthRepositoryMB(db)

    def create_user_sessionMB(
        self,
        user_id: int,
        device_name: str | None = None,
        ip_address: str | None = None,
    ):

        expires_at = datetime.now(timezone.utc) + timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        )

        return self.session_repository.create_user_sessionMB(
            user_id=user_id,
            session_key=str(uuid.uuid4()),
            expires_at=expires_at,
            device_name=device_name,
            ip_address=ip_address,
        )

    def get_active_sessionMB(
        self,
        session_key: str,
        user_id: int | None = None,
        lock: bool = False,
    ):

        session_record = self.session_repository.get_session_by_keyMB(
            session_key,
            lock=lock,
        )

        if not session_record:
            return None

        now = datetime.now(timezone.utc)

        if session_record.revoked_at is not None:
            return None

        if session_record.expires_at <= now:
            return None

        if user_id is not None and session_record.user_id != user_id:
            return None

        return session_record

    def get_user_sessionsMB(self, user_id: int):

        return self.session_repository.get_user_sessionsMB(user_id)

    def revoke_user_sessionMB(
        self,
        user_id: int,
        session_key: str,
    ):

        try:
            session_record = (
                self.session_repository.get_session_by_keyMB(
                    session_key,
                    lock=True,
                )
            )

            if not session_record or session_record.user_id != user_id:
                raise UserNotFoundErrorMB("Session not found")

            self.session_repository.revoke_sessionMB(
                session_record
            )

            self.auth_repository.revoke_refresh_tokens_by_sessionMB(
                session_key
            )

            self.db.commit()

            return True

        except Exception:
            self.db.rollback()
            raise

    def revoke_all_user_sessionsMB(self, user_id: int):

        try:
            self.session_repository.revoke_all_user_sessionsMB(
                user_id
            )

            self.auth_repository.revoke_all_user_refresh_tokensMB(
                user_id
            )

            self.db.commit()

            return True

        except Exception:
            self.db.rollback()
            raise

    def update_session_activityMB(self, session_record):

        return self.session_repository.update_session_activityMB(
            session_record
        )