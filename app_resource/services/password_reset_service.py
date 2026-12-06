
import hashlib
import secrets

from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app_resource.core.config import settings
from app_resource.core.security import (
    hash_passwordMB,
    verify_passwordMB,
)
from app_resource.core.exceptions import (
    UserNotFoundErrorMB,
    PasswordResetTokenInvalidErrorMB,
    PasswordResetTokenExpiredErrorMB,
    PasswordResetTokenUsedErrorMB,
    InvalidCurrentPasswordErrorMB,
)
from app_resource.repositories.user_repository import UserRepositoryMB
from app_resource.repositories.password_reset_repository import (
    PasswordResetRepositoryMB,
)
from app_resource.repositories.auth_repository import AuthRepositoryMB
from app_resource.repositories.session_repository import SessionRepositoryMB
from app_resource.services.email_service import EmailServiceMB


class PasswordResetServiceMB:

    def __init__(self, db: Session):
        self.db = db
        self.user_repository = UserRepositoryMB(db)
        self.token_repository = PasswordResetRepositoryMB(db)
        self.auth_repository = AuthRepositoryMB(db)
        self.session_repository = SessionRepositoryMB(db)
        self.email_service = EmailServiceMB()

    @staticmethod
    def normalize_datetimeMB(
        value: datetime,
    ) -> datetime:

        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)

        return value.astimezone(timezone.utc)

    def generate_password_reset_tokenMB(self):

        return secrets.token_urlsafe(48)

    def hash_password_reset_tokenMB(self, token: str):

        return hashlib.sha256(
            token.encode("utf-8")
        ).hexdigest()

    def request_password_resetMB(self, email: str):

        user = self.user_repository.get_user_by_emailMB(email)

        if not user:
            return {
                "message": (
                    "If the account exists, "
                    "a password reset email will be sent"
                )
            }

        token = self.generate_password_reset_tokenMB()

        token_hash = self.hash_password_reset_tokenMB(token)

        now = datetime.now(timezone.utc)

        expires_at = now + timedelta(
            minutes=settings.PASSWORD_RESET_TOKEN_EXPIRE_MINUTES
        )

        try:
            self.token_repository.revoke_user_password_reset_tokensMB(
                user.id
            )

            self.token_repository.create_password_reset_tokenMB(
                user_id=user.id,
                token_hash=token_hash,
                expires_at=expires_at,
            )

            self.db.commit()

        except Exception:
            self.db.rollback()
            raise

        self.email_service.send_password_reset_emailMB(
            user.email,
            token,
        )

        return {
            "message": (
                "If the account exists, "
                "a password reset email will be sent"
            )
        }

    def validate_password_reset_tokenMB(self, token: str):

        token_hash = self.hash_password_reset_tokenMB(token)

        record = self.token_repository.get_password_reset_tokenMB(
            token_hash
        )

        if not record:
            raise PasswordResetTokenInvalidErrorMB(
                "Invalid password reset token"
            )

        if record.used_at is not None:
            raise PasswordResetTokenUsedErrorMB(
                "Password reset token already used"
            )

        now = datetime.now(timezone.utc)

        expires_at = self.normalize_datetimeMB(
            record.expires_at
        )

        if expires_at <= now:
            raise PasswordResetTokenExpiredErrorMB(
                "Password reset token expired"
            )

        return record

    def revoke_user_authentication_sessionsMB(
        self,
        user_id: int,
    ):

        self.session_repository.revoke_all_user_sessionsMB(
            user_id
        )

        self.auth_repository.revoke_all_user_refresh_tokensMB(
            user_id
        )

    def reset_user_passwordMB(
        self,
        token: str,
        new_password: str,
    ):

        try:
            record = self.validate_password_reset_tokenMB(
                token
            )

            user = self.user_repository.get_user_by_idMB(
                record.user_id
            )

            if not user:
                raise UserNotFoundErrorMB("User not found")

            self.user_repository.update_user_passwordMB(
                user,
                hash_passwordMB(new_password),
            )

            self.token_repository.mark_password_reset_token_as_usedMB(
                record
            )

            self.token_repository.revoke_user_password_reset_tokensMB(
                user.id
            )

            self.revoke_user_authentication_sessionsMB(
                user.id
            )

            self.db.commit()

            return {
                "message": "Password reset successfully"
            }

        except Exception:
            self.db.rollback()
            raise

    def change_authenticated_user_passwordMB(
        self,
        user_id: int,
        current_password: str,
        new_password: str,
    ):

        try:
            user = self.user_repository.get_user_by_idMB(user_id)

            if not user:
                raise UserNotFoundErrorMB("User not found")

            if not user.hashed_password or not verify_passwordMB(
                current_password,
                user.hashed_password,
            ):
                raise InvalidCurrentPasswordErrorMB(
                    "Current password is incorrect"
                )

            self.user_repository.update_user_passwordMB(
                user,
                hash_passwordMB(new_password),
            )

            self.token_repository.revoke_user_password_reset_tokensMB(
                user.id
            )

            self.revoke_user_authentication_sessionsMB(
                user.id
            )

            self.db.commit()

            return {
                "message": "Password changed successfully"
            }

        except Exception:
            self.db.rollback()
            raise
