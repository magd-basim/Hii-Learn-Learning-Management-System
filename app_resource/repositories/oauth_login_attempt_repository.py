from datetime import datetime

from sqlalchemy import select, delete
from sqlalchemy.orm import Session

from app_resource.models.oauth_login_attempt import (
    OAuthLoginAttemptModelMB,
)


class OAuthLoginAttemptRepositoryMB:

    def __init__(self, db: Session):

        self.db = db

    def create_login_attemptMB(
        self,
        state_hash: str,
        nonce_hash: str,
        code_verifier_encrypted: str,
        expires_at: datetime,
        link_user_id: int | None = None,
    ):

        attempt = OAuthLoginAttemptModelMB(
            state_hash=state_hash,
            nonce_hash=nonce_hash,
            code_verifier_encrypted=code_verifier_encrypted,
            expires_at=expires_at,
            link_user_id=link_user_id,
        )

        self.db.add(attempt)
        self.db.flush()
        self.db.refresh(attempt)

        return attempt

    def get_login_attemptMB(
        self,
        state_hash: str,
    ):

        statement = (
            select(OAuthLoginAttemptModelMB)
            .where(
                OAuthLoginAttemptModelMB.state_hash == state_hash
            )
            .with_for_update()
        )

        return self.db.scalar(statement)

    def mark_login_attempt_as_usedMB(
        self,
        attempt,
    ):

        attempt.used_at = datetime.now().astimezone()

        self.db.flush()

        return attempt

    def delete_expired_login_attemptsMB(
        self,
        current_time: datetime,
    ):

        statement = delete(
            OAuthLoginAttemptModelMB
        ).where(
            OAuthLoginAttemptModelMB.expires_at < current_time
        )

        result = self.db.execute(statement)

        return result.rowcount