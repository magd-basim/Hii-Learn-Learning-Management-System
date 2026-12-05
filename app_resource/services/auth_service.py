from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session

from app_resource.core.config import settings
from app_resource.core.exceptions import (
    UserAlreadyExistsErrorMB,
    UserNotFoundErrorMB,
    InvalidCredentialsErrorMB,
    InactiveUserErrorMB,
    LockedUserAccountErrorMB,
    InvalidTokenErrorMB,
    RevokedTokenErrorMB,
)
from app_resource.core.security import (
    hash_passwordMB,
    verify_passwordMB,
    create_access_tokenMB,
    create_refresh_tokenMB,
    decode_access_tokenMB,
    hash_refresh_tokenMB,
    verify_refresh_tokenMB,
)
from app_resource.models.user import UserModelMB
from app_resource.repositories.user_repository import UserRepositoryMB
from app_resource.repositories.auth_repository import AuthRepositoryMB

from app_resource.services.email_verification_service import EmailVerificationServiceMB
class AuthServiceMB:

    MAX_FAILED_ATTEMPTS = 5
    LOCK_DURATION_MINUTES = 15

    def __init__(self, db: Session):
        self.db = db
        self.user_repository = UserRepositoryMB(db)
        self.auth_repository = AuthRepositoryMB(db)

    def register_userMB(self, user_data):

        if self.user_repository.get_user_by_emailMB(user_data.email):
            raise UserAlreadyExistsErrorMB("Email already exists")

        if self.user_repository.get_user_by_usernameMB(user_data.username):
            raise UserAlreadyExistsErrorMB("Username already exists")

        try:
            hashed_password = hash_passwordMB(user_data.password)

            new_user = self.user_repository.create_userMB({
                "username": user_data.username,
                "email": user_data.email,
                "hashed_password": hashed_password,
                "first_name": user_data.first_name,
                "last_name": user_data.last_name
            })

            self.db.commit()
            self.db.refresh(new_user)

        except Exception:
            self.db.rollback()
            raise
        EmailVerificationServiceMB(
            self.db
        ).create_email_verification_requestMB(new_user)
        
        return new_user
    
    def authenticate_userMB(
        self,
        email: str,
        password: str
    ) -> UserModelMB:

        user = self.user_repository.get_user_by_emailMB(email)

        if not user:
            raise InvalidCredentialsErrorMB("Invalid email or password")

        if not user.is_active:
            raise InactiveUserErrorMB("Account is inactive")

        now = datetime.now(timezone.utc)
        
        if not user.is_verified:
             raise InvalidCredentialsErrorMB(
            "Email verification is required"
    )

        if user.is_locked:

            if user.locked_until and user.locked_until <= now:
                user.is_locked = False
                user.locked_until = None
                user.failed_login_attempts = 0
            else:
                raise LockedUserAccountErrorMB("Account is locked")

        if not user.hashed_password or not verify_passwordMB(
            password,
            user.hashed_password
        ):

            user.failed_login_attempts += 1

            if user.failed_login_attempts >= self.MAX_FAILED_ATTEMPTS:
                user.is_locked = True
                user.locked_until = now + timedelta(
                    minutes=self.LOCK_DURATION_MINUTES
                )

            try:
                self.db.commit()
            except Exception:
                self.db.rollback()
                raise

            raise InvalidCredentialsErrorMB("Invalid email or password")

        user.failed_login_attempts = 0
        user.is_locked = False
        user.locked_until = None

        try:
            self.db.commit()
            self.db.refresh(user)
        except Exception:
            self.db.rollback()
            raise

        return user

    def login_userMB(
        self,
        email: str,
        password: str,
        device_name: str | None = None,
        ip_address: str | None = None
    ):

        user = self.authenticate_userMB(email, password)

        access_token = create_access_tokenMB(user.id)

        refresh_token, jti = create_refresh_tokenMB(user.id)

        expires_at = datetime.now(timezone.utc) + timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        )

        try:
            self.auth_repository.create_refresh_token_recordMB(
                user_id=user.id,
                token_hash=hash_refresh_tokenMB(refresh_token),
                jti=jti,
                expires_at=expires_at,
                device_name=device_name,
                ip_address=ip_address
            )

            self.db.commit()

        except Exception:
            self.db.rollback()
            raise

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
        }
        
    def create_authenticated_sessionMB(
        self,
        user: UserModelMB,
        device_name: str | None = None,
        ip_address: str | None = None,
    ):

        if not user.is_active:

            raise InactiveUserErrorMB(
                "Account is inactive"
            )

        access_token = create_access_tokenMB(user.id)

        refresh_token, jti = create_refresh_tokenMB(user.id)

        expires_at = datetime.now(timezone.utc) + timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        )

        try:

            self.auth_repository.create_refresh_token_recordMB(
                user_id=user.id,
                token_hash=hash_refresh_tokenMB(refresh_token),
                jti=jti,
                expires_at=expires_at,
                device_name=device_name,
                ip_address=ip_address,
            )

            self.db.commit()

        except Exception:

            self.db.rollback()
            raise

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "expires_in": (
                settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
            ),
        }

    def refresh_user_access_tokenMB(self, refresh_token: str):

        payload = decode_access_tokenMB(refresh_token)

        if payload.get("type") != "refresh":
            raise InvalidTokenErrorMB("Refresh token required")

        jti = payload.get("jti")

        if not isinstance(jti, str) or not jti:
            raise InvalidTokenErrorMB("Token identifier missing")

        record = self.auth_repository.get_refresh_token_by_jtiMB(jti)

        if not record:
            raise InvalidTokenErrorMB("Refresh token not found")

        if not verify_refresh_tokenMB(refresh_token, record.token_hash):
            raise InvalidTokenErrorMB("Invalid refresh token")

        if str(payload.get("sub")) != str(record.user_id):
            raise InvalidTokenErrorMB("Token subject mismatch")

        try:
            if record.revoked_at is not None:

                self.auth_repository.revoke_all_user_refresh_tokensMB(
                    record.user_id
                )

                self.db.commit()

                raise RevokedTokenErrorMB(
                    "Refresh token reuse detected"
                )

            user = self.user_repository.get_user_by_idMB(
                record.user_id
            )

            if not user:
                raise UserNotFoundErrorMB("User not found")

            if not user.is_active:
                raise InactiveUserErrorMB("Account is inactive")

            if user.is_locked:
                raise LockedUserAccountErrorMB("Account is locked")

            new_access_token = create_access_tokenMB(user.id)

            new_refresh_token, new_jti = create_refresh_tokenMB(user.id)

            expires_at = datetime.now(timezone.utc) + timedelta(
                days=settings.REFRESH_TOKEN_EXPIRE_DAYS
            )

            new_record = self.auth_repository.create_refresh_token_recordMB(
                user_id=user.id,
                token_hash=hash_refresh_tokenMB(new_refresh_token),
                jti=new_jti,
                expires_at=expires_at
            )

            self.auth_repository.replace_refresh_tokenMB(
                record,
                new_record
            )

            self.db.commit()

            return {
                "access_token": new_access_token,
                "refresh_token": new_refresh_token,
                "token_type": "bearer",
                "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
            }

        except RevokedTokenErrorMB:
            raise

        except Exception:
            self.db.rollback()
            raise

    def logout_userMB(self, refresh_token: str):

        payload = decode_access_tokenMB(refresh_token)

        if payload.get("type") != "refresh":
            raise InvalidTokenErrorMB("Refresh token required")

        jti = payload.get("jti")

        if not isinstance(jti, str) or not jti:
            raise InvalidTokenErrorMB("Token identifier missing")

        record = self.auth_repository.get_refresh_token_by_jtiMB(jti)

        if not record:
            raise InvalidTokenErrorMB("Refresh token not found")

        if not verify_refresh_tokenMB(
            refresh_token,
            record.token_hash
        ):
            raise InvalidTokenErrorMB("Invalid refresh token")

        if str(payload.get("sub")) != str(record.user_id):
            raise InvalidTokenErrorMB("Token subject mismatch")

        if record.revoked_at is not None:
            raise RevokedTokenErrorMB("Token already revoked")

        try:
            self.auth_repository.revoke_refresh_tokenMB(record)
            self.db.commit()

            return True

        except Exception:
            self.db.rollback()
            raise

    def logout_all_user_sessionsMB(self, user_id: int):

        try:
            self.auth_repository.revoke_all_user_refresh_tokensMB(
                user_id
            )

            self.db.commit()

            return True

        except Exception:
            self.db.rollback()
            raise

    def validate_user_accessMB(self, access_token: str):

        payload = decode_access_tokenMB(access_token)

        if payload.get("type") != "access":
            raise InvalidTokenErrorMB("Access token required")

        try:
            user_id = int(payload["sub"])
        except (KeyError, ValueError, TypeError):
            raise InvalidTokenErrorMB("Invalid token subject")

        user = self.user_repository.get_user_by_idMB(user_id)

        if not user:
            raise UserNotFoundErrorMB("User not found")

        if not user.is_active:
            raise InactiveUserErrorMB("Account is inactive")

        if user.is_locked:
            raise LockedUserAccountErrorMB("Account is locked")

        return user