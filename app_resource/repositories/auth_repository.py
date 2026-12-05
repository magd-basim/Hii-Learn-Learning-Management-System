from datetime import datetime, timezone

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app_resource.models.refresh_token import RefreshTokenModelMB


class AuthRepositoryMB:

    def __init__(self, db: Session):
        self.db = db

    def create_refresh_token_recordMB(
        self,
        user_id: int,
        token_hash: str,
        jti: str,
        expires_at: datetime,
        device_name: str | None = None,
        ip_address: str | None = None,
        session_id: str | None = None,
        token_family_id: str | None = None,
    ):

        record = RefreshTokenModelMB(
            user_id=user_id,
            token_hash=token_hash,
            jti=jti,
            expires_at=expires_at,
            device_name=device_name,
            ip_address=ip_address,
            session_id=session_id,
            token_family_id=token_family_id,
        )

        self.db.add(record)
        self.db.flush()
        self.db.refresh(record)

        return record

    def get_refresh_token_by_idMB(self, token_id: int):

        statement = select(RefreshTokenModelMB).where(
            RefreshTokenModelMB.id == token_id
        )

        return self.db.scalar(statement)

    def get_refresh_token_by_jtiMB(self, jti: str):

        statement = (
            select(RefreshTokenModelMB)
            .where(RefreshTokenModelMB.jti == jti)
            .with_for_update()
        )

        return self.db.scalar(statement)

    def revoke_refresh_tokenMB(self, record):

        record.revoked_at = datetime.now(timezone.utc)

        self.db.flush()

        return record

    def revoke_all_user_refresh_tokensMB(self, user_id: int):

        statement = (
            update(RefreshTokenModelMB)
            .where(
                RefreshTokenModelMB.user_id == user_id,
                RefreshTokenModelMB.revoked_at.is_(None),
            )
            .values(
                revoked_at=datetime.now(timezone.utc)
            )
        )

        self.db.execute(statement)

    def revoke_refresh_tokens_by_sessionMB(
        self,
        session_id: str,
    ):

        statement = (
            update(RefreshTokenModelMB)
            .where(
                RefreshTokenModelMB.session_id == session_id,
                RefreshTokenModelMB.revoked_at.is_(None),
            )
            .values(
                revoked_at=datetime.now(timezone.utc)
            )
        )

        self.db.execute(statement)

    def revoke_refresh_tokens_by_familyMB(
        self,
        token_family_id: str,
    ):

        statement = (
            update(RefreshTokenModelMB)
            .where(
                RefreshTokenModelMB.token_family_id == token_family_id,
                RefreshTokenModelMB.revoked_at.is_(None),
            )
            .values(
                revoked_at=datetime.now(timezone.utc)
            )
        )

        self.db.execute(statement)

    def replace_refresh_tokenMB(
        self,
        old_record,
        new_record,
    ):

        old_record.revoked_at = datetime.now(timezone.utc)
        old_record.replaced_by_token_id = new_record.id

        self.db.flush()

        return old_record