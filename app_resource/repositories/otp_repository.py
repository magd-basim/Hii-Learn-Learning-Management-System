
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app_resource.models.otp_code import OTPCodeModelMB


class OTPRepositoryMB:

    def __init__(self, db: Session):
        self.db = db

    def create_otp_codeMB(
        self,
        user_id: int,
        code_hash: str,
        purpose: str,
        expires_at: datetime,
        challenge_id: int | None = None,
    ):

        record = OTPCodeModelMB(
            user_id=user_id,
            code_hash=code_hash,
            purpose=purpose,
            expires_at=expires_at,
            challenge_id=challenge_id,
        )

        self.db.add(record)
        self.db.flush()
        self.db.refresh(record)

        return record

    def get_latest_active_otpMB(
        self,
        user_id: int,
        purpose: str,
        challenge_id: int | None = None,
    ):

        statement = (
            select(OTPCodeModelMB)
            .where(
                OTPCodeModelMB.user_id == user_id,
                OTPCodeModelMB.purpose == purpose,
                OTPCodeModelMB.challenge_id == challenge_id,
                OTPCodeModelMB.used_at.is_(None),
                OTPCodeModelMB.expires_at > datetime.now(timezone.utc),
            )
            .order_by(OTPCodeModelMB.created_at.desc())
            .limit(1)
            .with_for_update()
        )

        return self.db.scalar(statement)

    def get_latest_otp_for_resendMB(
        self,
        user_id: int,
        purpose: str,
    ):

        statement = (
            select(OTPCodeModelMB)
            .where(
                OTPCodeModelMB.user_id == user_id,
                OTPCodeModelMB.purpose == purpose,
            )
            .order_by(OTPCodeModelMB.created_at.desc())
            .limit(1)
        )

        return self.db.scalar(statement)

    def mark_otp_as_usedMB(self, record):

        record.used_at = datetime.now(timezone.utc)

        self.db.flush()

        return record

    def increase_otp_attemptsMB(self, record):

        record.attempts += 1

        self.db.flush()

        return record

    def create_login_challengeMB(
        self,
        user_id: int,
        challenge_hash: str,
        expires_at: datetime,
    ):

        record = OTPCodeModelMB(
            user_id=user_id,
            code_hash=challenge_hash,
            purpose="login_challenge",
            expires_at=expires_at,
        )

        self.db.add(record)
        self.db.flush()
        self.db.refresh(record)

        return record

    def get_login_challengeMB(
        self,
        challenge_hash: str,
    ):

        statement = (
            select(OTPCodeModelMB)
            .where(
                OTPCodeModelMB.code_hash == challenge_hash,
                OTPCodeModelMB.purpose == "login_challenge",
                OTPCodeModelMB.used_at.is_(None),
                OTPCodeModelMB.expires_at > datetime.now(timezone.utc),
            )
            .with_for_update()
        )

        return self.db.scalar(statement)
