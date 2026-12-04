from datetime import datetime

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app_resource.models.password_reset_token import (
    PasswordResetTokenModelMB,
)


class PasswordResetRepositoryMB:

    def __init__(self, db: Session):
        self.db = db

    def create_password_reset_tokenMB(
        self,
        user_id: int,
        token_hash: str,
        expires_at: datetime
    ):

        record = PasswordResetTokenModelMB(
            user_id=user_id,
            token_hash=token_hash,
            expires_at=expires_at
        )

        self.db.add(record)
        self.db.flush()
        self.db.refresh(record)

        return record

    def get_password_reset_tokenMB(self, token_hash: str):

        statement = (
            select(PasswordResetTokenModelMB)
            .where(
                PasswordResetTokenModelMB.token_hash == token_hash
            )
            .with_for_update()
        )

        return self.db.scalar(statement)

    def mark_password_reset_token_as_usedMB(self, record):

        record.used_at = datetime.now().astimezone()

        self.db.flush()

        return record

    def revoke_user_password_reset_tokensMB(self, user_id: int):

        statement = (
            update(PasswordResetTokenModelMB)
            .where(
                PasswordResetTokenModelMB.user_id == user_id,
                PasswordResetTokenModelMB.used_at.is_(None)
            )
            .values(used_at=datetime.now().astimezone())
        )

        self.db.execute(statement)

    def delete_expired_password_reset_tokensMB(
        self,
        current_time: datetime
    ):

        statement = (
            select(PasswordResetTokenModelMB)
            .where(
                PasswordResetTokenModelMB.expires_at < current_time
            )
        )

        records = self.db.scalars(statement).all()

        for record in records:
            self.db.delete(record)

        self.db.flush()

        return len(records)
