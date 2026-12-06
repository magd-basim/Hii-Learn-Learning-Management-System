
import uuid

from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app_resource.core.config import settings
from app_resource.core.exceptions import UserNotFoundErrorMB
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

    def detect_device_typeMB(
        self,
        user_agent: str | None,
    ):

        if not user_agent:
            return "unknown"

        normalized_agent = user_agent.lower()

        if any(
            keyword in normalized_agent
            for keyword in ("ipad", "tablet")
        ):
            return "tablet"

        if any(
            keyword in normalized_agent
            for keyword in (
                "mobile",
                "iphone",
                "android",
            )
        ):
            return "mobile"

        return "desktop"

    def create_user_sessionMB(
        self,
        user_id: int,
        device_name: str | None = None,
        ip_address: str | None = None,
        device_type: str | None = None,
        user_agent: str | None = None,
    ):

        actual_user_agent = user_agent or device_name

        actual_device_type = (
            device_type
            or self.detect_device_typeMB(actual_user_agent)
        )

        expires_at = datetime.now(timezone.utc) + timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        )

        return self.session_repository.create_user_sessionMB(
            user_id=user_id,
            session_key=str(uuid.uuid4()),
            expires_at=expires_at,
            device_name=device_name,
            device_type=actual_device_type,
            user_agent=actual_user_agent,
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

        expires_at = session_record.expires_at

        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(
                tzinfo=timezone.utc
            )

        if session_record.revoked_at is not None:
            return None

        if expires_at <= now:
            return None

        if (
            user_id is not None
            and session_record.user_id != user_id
        ):
            return None

        return session_record

    def get_user_sessionsMB(
        self,
        user_id: int,
    ):

        return self.session_repository.get_user_sessionsMB(
            user_id
        )

    def get_current_user_session_detailsMB(
        self,
        user_id: int,
        session_key: str,
    ):

        session_record = self.get_active_sessionMB(
            session_key=session_key,
            user_id=user_id,
        )

        if not session_record:
            raise UserNotFoundErrorMB(
                "Session not found"
            )

        return session_record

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

            if (
                not session_record
                or session_record.user_id != user_id
            ):
                raise UserNotFoundErrorMB(
                    "Session not found"
                )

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

    def revoke_other_user_sessionsMB(
        self,
        user_id: int,
        current_session_key: str,
    ):

        try:

            sessions = self.session_repository.get_user_sessionsMB(
                user_id
            )

            revoked_count = 0

            for session_record in sessions:

                if session_record.session_key == current_session_key:
                    continue

                self.session_repository.revoke_sessionMB(
                    session_record
                )

                self.auth_repository.revoke_refresh_tokens_by_sessionMB(
                    session_record.session_key
                )

                revoked_count += 1

            self.db.commit()

            return revoked_count

        except Exception:

            self.db.rollback()
            raise

    def revoke_all_user_sessionsMB(
        self,
        user_id: int,
    ):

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

    def update_session_activityMB(
        self,
        session_record,
    ):

        return self.session_repository.update_session_activityMB(
            session_record
        )
