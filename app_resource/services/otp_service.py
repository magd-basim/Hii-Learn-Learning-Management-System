
import hashlib
import hmac
import secrets

from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app_resource.core.config import settings
from app_resource.core.exceptions import (
    OTPInvalidErrorMB,
    OTPExpiredErrorMB,
    OTPAttemptsExceededErrorMB,
    OTPResendWaitErrorMB,
)
from app_resource.repositories.otp_repository import OTPRepositoryMB
from app_resource.services.email_service import EmailServiceMB


class OTPServiceMB:

    def __init__(self, db: Session):

        self.db = db
        self.otp_repository = OTPRepositoryMB(db)
        self.email_service = EmailServiceMB()

    def hash_otpMB(
        self,
        user_id: int,
        purpose: str,
        code: str,
        challenge_id: int | None = None,
    ):

        secret = settings.EMAIL_OTP_SECRET.get_secret_value()

        value = (
            f"{user_id}:{purpose}:{challenge_id}:{code}"
        )

        return hmac.new(
            secret.encode("utf-8"),
            value.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

    def generate_otpMB(self):

        return f"{secrets.randbelow(1_000_000):06d}"

    def create_and_send_otpMB(
        self,
        user,
        purpose: str,
        challenge_id: int | None = None,
    ):

        latest_record = (
            self.otp_repository.get_latest_otp_for_resendMB(
                user.id,
                purpose,
            )
        )

        if latest_record:

            now = datetime.now(timezone.utc)

            created_at = latest_record.created_at

            if created_at.tzinfo is None:
                created_at = created_at.replace(
                    tzinfo=timezone.utc
                )

            elapsed_seconds = (
                now - created_at
            ).total_seconds()

            if elapsed_seconds < settings.TWO_FACTOR_RESEND_WAIT_SECONDS:
                raise OTPResendWaitErrorMB(
                    "Please wait before requesting another code"
                )

        code = self.generate_otpMB()

        code_hash = self.hash_otpMB(
            user_id=user.id,
            purpose=purpose,
            code=code,
            challenge_id=challenge_id,
        )

        expires_at = datetime.now(timezone.utc) + timedelta(
            minutes=settings.TWO_FACTOR_CODE_EXPIRE_MINUTES
        )

        try:

            record = self.otp_repository.create_otp_codeMB(
                user_id=user.id,
                code_hash=code_hash,
                purpose=purpose,
                expires_at=expires_at,
                challenge_id=challenge_id,
            )

            self.email_service.send_emailMB(
                recipient=user.email,
                subject="Hii Learn - Verification Code",
                body=(
                    "Your verification code is: "
                    f"{code}\n\n"
                    f"This code expires in "
                    f"{settings.TWO_FACTOR_CODE_EXPIRE_MINUTES} minutes."
                ),
            )

            self.db.commit()

            return record

        except Exception:

            self.db.rollback()
            raise

    def verify_otpMB(
        self,
        user_id: int,
        purpose: str,
        code: str,
        challenge_id: int | None = None,
        commit: bool = True,
    ):

        record = self.otp_repository.get_latest_active_otpMB(
            user_id=user_id,
            purpose=purpose,
            challenge_id=challenge_id,
        )

        if not record:
            raise OTPExpiredErrorMB(
                "OTP is invalid, expired, or already used"
            )

        if record.attempts >= settings.TWO_FACTOR_MAX_ATTEMPTS:

            self.db.commit()

            raise OTPAttemptsExceededErrorMB(
                "Maximum OTP attempts exceeded"
            )

        expected_hash = self.hash_otpMB(
            user_id=user_id,
            purpose=purpose,
            code=code,
            challenge_id=challenge_id,
        )

        if not hmac.compare_digest(
            record.code_hash,
            expected_hash,
        ):

            self.otp_repository.increase_otp_attemptsMB(
                record
            )

            # Persist failed attempts even when login verification
            # is being performed inside a larger transaction.
            self.db.commit()

            raise OTPInvalidErrorMB(
                "Invalid verification code"
            )

        try:

            self.otp_repository.mark_otp_as_usedMB(
                record
            )

            if commit:
                self.db.commit()
            else:
                self.db.flush()

            return True

        except Exception:

            self.db.rollback()
            raise
