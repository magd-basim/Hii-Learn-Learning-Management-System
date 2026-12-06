from datetime import datetime, timezone

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app_resource.models.user_session import UserSessionModelMB


class SessionRepositoryMB:

    def __init__(self, db: Session):
        self.db = db

    def create_user_sessionMB(
        self,
        user_id: int,
        session_key: str,
        expires_at: datetime,
        device_name: str | None = None,
        device_type: str | None = None,
        user_agent: str | None = None,
        ip_address: str | None = None,
    ):

        session_record = UserSessionModelMB(
            user_id=user_id,
            session_key=session_key,
            expires_at=expires_at,
            device_name=device_name,
            device_type=device_type,
            user_agent=user_agent,
            ip_address=ip_address,
        )

        self.db.add(session_record)
        self.db.flush()
        self.db.refresh(session_record)

        return session_record

    def get_session_by_keyMB(
        self,
        session_key: str,
        lock: bool = False,
    ):

        statement = select(UserSessionModelMB).where(
            UserSessionModelMB.session_key == session_key
        )

        if lock:
            statement = statement.with_for_update()

        return self.db.scalar(statement)

    def get_user_sessionsMB(self, user_id: int):

        now = datetime.now(timezone.utc)

        statement = (
            select(UserSessionModelMB)
            .where(
                UserSessionModelMB.user_id == user_id,
                UserSessionModelMB.revoked_at.is_(None),
                UserSessionModelMB.expires_at > now,
            )
            .order_by(UserSessionModelMB.last_activity_at.desc())
        )

        return list(self.db.scalars(statement).all())

    def revoke_sessionMB(self, session_record):

        if session_record.revoked_at is None:
            session_record.revoked_at = datetime.now(timezone.utc)

        self.db.flush()

        return session_record

    def revoke_all_user_sessionsMB(self, user_id: int):

        statement = (
            update(UserSessionModelMB)
            .where(
                UserSessionModelMB.user_id == user_id,
                UserSessionModelMB.revoked_at.is_(None),
            )
            .values(
                revoked_at=datetime.now(timezone.utc)
            )
        )

        self.db.execute(statement)

    def update_session_activityMB(self, session_record):

        session_record.last_activity_at = datetime.now(timezone.utc)

        self.db.flush()

        return session_record