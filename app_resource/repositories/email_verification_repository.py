from datetime import datetime

from sqlalchemy import select, update, desc
from sqlalchemy.orm import Session

from app_resource.models.email_verification_token import (
    EmailVerificationTokenModelMB,
)


class EmailVerificationRepositoryMB:

    def __init__(self, db: Session):
        self.db = db

    def create_verification_tokenMB(
        self,
        user_id: int,
        token_hash: str,
        expires_at: datetime
    ):

        record = EmailVerificationTokenModelMB(
            user_id=user_id,
            token_hash=token_hash,
            expires_at=expires_at
        )

        self.db.add(record)
        self.db.flush()
        self.db.refresh(record)

        return record

    def get_latest_verification_tokenMB(
        self,
        user_id: int,
    ):

        statement = (
            select(EmailVerificationTokenModelMB)
            .where(
                EmailVerificationTokenModelMB.user_id == user_id
            )
            .order_by(
                desc(EmailVerificationTokenModelMB.created_at)
            )
            .limit(1)
        )

        return self.db.scalar(statement)

    def get_verification_token_by_hashMB(
        self,
        token_hash: str
    ):

        statement = (
            select(EmailVerificationTokenModelMB)
            .where(
                EmailVerificationTokenModelMB.token_hash == token_hash
            )
            .with_for_update()
        )

        return self.db.scalar(statement)

    def mark_verification_token_as_usedMB(self, record):

        record.used_at = datetime.now().astimezone()

        self.db.flush()

        return record

    def revoke_user_verification_tokensMB(self, user_id: int):

        statement = (
            update(EmailVerificationTokenModelMB)
            .where(
                EmailVerificationTokenModelMB.user_id == user_id,
                EmailVerificationTokenModelMB.used_at.is_(None)
            )
            .values(used_at=datetime.now().astimezone())
        )

        self.db.execute(statement)

    def delete_expired_verification_tokensMB(
        self,
        current_time: datetime
    ):

        statement = (
            select(EmailVerificationTokenModelMB)
            .where(
                EmailVerificationTokenModelMB.expires_at < current_time
            )
        )

        records = self.db.scalars(statement).all()

        for record in records:
            self.db.delete(record)

        self.db.flush()

        return len(records)