import hashlib
import secrets

from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session

from app_resource.core.config import settings
from app_resource.core.exceptions import (
    UserNotFoundErrorMB,
    EmailAlreadyVerifiedErrorMB,
    EmailVerificationTokenInvalidErrorMB,
    EmailVerificationTokenExpiredErrorMB,
    EmailVerificationTokenUsedErrorMB,
)
from app_resource.models.user import UserModelMB
from app_resource.repositories.user_repository import UserRepositoryMB
from app_resource.repositories.email_verification_repository import (
    EmailVerificationRepositoryMB,
)
from app_resource.services.email_service import EmailServiceMB


class EmailVerificationServiceMB:

    def __init__(self, db: Session):
        self.db = db
        self.user_repository = UserRepositoryMB(db)
        self.token_repository = EmailVerificationRepositoryMB(db)
        self.email_service = EmailServiceMB()

    def generate_verification_tokenMB(self):

        return secrets.token_urlsafe(48)

    def hash_verification_tokenMB(self, token: str):

        return hashlib.sha256(
            token.encode("utf-8")
        ).hexdigest()

    def create_email_verification_requestMB(
        self,
        user: UserModelMB
    ):

        if user.is_verified:
            raise EmailAlreadyVerifiedErrorMB(
                "Email is already verified"
            )

        token = self.generate_verification_tokenMB()
        token_hash = self.hash_verification_tokenMB(token)

        now = datetime.now(timezone.utc)

        expires_at = now + timedelta(
            minutes=settings.EMAIL_VERIFICATION_TOKEN_EXPIRE_MINUTES
        )

        try:
            self.token_repository.revoke_user_verification_tokensMB(
                user.id
            )

            self.token_repository.create_verification_tokenMB(
                user_id=user.id,
                token_hash=token_hash,
                expires_at=expires_at
            )

            self.db.commit()

        except Exception:
            self.db.rollback()
            raise

        self.email_service.send_verification_emailMB(
            user.email,
            token
        )

        return {
            "message": "Verification email sent",
            "is_verified": False
        }

    def validate_email_verification_tokenMB(self, token: str):

        token_hash = self.hash_verification_tokenMB(token)

        record = self.token_repository.get_verification_token_by_hashMB(
            token_hash
        )

        if not record:
            raise EmailVerificationTokenInvalidErrorMB(
                "Invalid verification token"
            )

        if record.used_at is not None:
            raise EmailVerificationTokenUsedErrorMB(
                "Verification token already used"
            )

        now = datetime.now(timezone.utc)

        if record.expires_at <= now:
            raise EmailVerificationTokenExpiredErrorMB(
                "Verification token expired"
            )

        return record

    def verify_user_emailMB(self, token: str):

        try:
            record = self.validate_email_verification_tokenMB(token)

            user = self.user_repository.get_user_by_idMB(
                record.user_id
            )

            if not user:
                raise UserNotFoundErrorMB("User not found")

            self.token_repository.mark_verification_token_as_usedMB(
                record
            )

            self.user_repository.update_user_verification_statusMB(
                user,
                True
            )

            self.token_repository.revoke_user_verification_tokensMB(
                user.id
            )

            self.db.commit()

            return {
                "message": "Email verified successfully",
                "is_verified": True
            }

        except Exception:
            self.db.rollback()
            raise

    def resend_verification_emailMB(self, user: UserModelMB):

        return self.create_email_verification_requestMB(user)
