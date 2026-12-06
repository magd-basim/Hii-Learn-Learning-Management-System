from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import secrets
import uuid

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
    LoginChallengeInvalidErrorMB,
    TwoFactorMethodErrorMB,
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
from app_resource.repositories.otp_repository import OTPRepositoryMB
from app_resource.repositories.two_factor_repository import TwoFactorRepositoryMB
from app_resource.services.email_verification_service import EmailVerificationServiceMB
from app_resource.services.otp_service import OTPServiceMB
from app_resource.services.two_factor_service import TwoFactorServiceMB
from app_resource.services.session_service import SessionServiceMB


class AuthServiceMB:

    MAX_FAILED_ATTEMPTS = 5
    LOCK_DURATION_MINUTES = 15

    def __init__(self, db: Session):
        self.db = db
        self.user_repository = UserRepositoryMB(db)
        self.auth_repository = AuthRepositoryMB(db)
        self.otp_repository = OTPRepositoryMB(db)
        self.two_factor_repository = TwoFactorRepositoryMB(db)
        self.otp_service = OTPServiceMB(db)
        self.two_factor_service = TwoFactorServiceMB(db)
        self.session_service = SessionServiceMB(db)

    @staticmethod
    def normalize_datetimeMB(
        value: datetime | None,
    ) -> datetime | None:

        if value is None:
            return None

        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)

        return value.astimezone(timezone.utc)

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
                "last_name": user_data.last_name,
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
        password: str,
    ) -> UserModelMB:

        user = self.user_repository.get_user_by_emailMB(email)

        if not user:
            raise InvalidCredentialsErrorMB(
                "Invalid email or password"
            )

        if not user.is_active:
            raise InactiveUserErrorMB(
                "Account is inactive"
            )

        if not user.is_verified:
            raise InvalidCredentialsErrorMB(
                "Email verification is required"
            )

        now = datetime.now(timezone.utc)

        if user.is_locked:

            locked_until = self.normalize_datetimeMB(
                user.locked_until
            )

            if locked_until is not None and locked_until <= now:
                user.is_locked = False
                user.locked_until = None
                user.failed_login_attempts = 0

            else:
                raise LockedUserAccountErrorMB(
                    "Account is locked"
                )

        if not user.hashed_password or not verify_passwordMB(
            password,
            user.hashed_password,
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

            raise InvalidCredentialsErrorMB(
                "Invalid email or password"
            )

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

    def hash_login_challengeMB(
        self,
        challenge_token: str,
    ):

        secret = settings.EMAIL_OTP_SECRET.get_secret_value()

        return hmac.new(
            secret.encode("utf-8"),
            challenge_token.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

    def create_two_factor_login_challengeMB(
        self,
        user: UserModelMB,
        device_name: str | None = None,
        ip_address: str | None = None,
    ):

        two_factor_record = (
            self.two_factor_repository.get_user_two_factorMB(
                user.id
            )
        )

        if not two_factor_record or not two_factor_record.is_enabled:
            return self.create_authenticated_sessionMB(
                user,
                device_name,
                ip_address,
            )

        if two_factor_record.method not in ("email", "totp"):
            raise TwoFactorMethodErrorMB(
                "Unsupported two-factor method"
            )

        challenge_token = secrets.token_urlsafe(32)

        challenge_hash = self.hash_login_challengeMB(
            challenge_token
        )

        expires_at = datetime.now(timezone.utc) + timedelta(
            minutes=settings.TWO_FACTOR_LOGIN_CHALLENGE_EXPIRE_MINUTES
        )

        try:
            challenge_record = self.otp_repository.create_login_challengeMB(
                user_id=user.id,
                challenge_hash=challenge_hash,
                expires_at=expires_at,
            )

            if two_factor_record.method == "email":
                self.otp_service.create_and_send_otpMB(
                    user=user,
                    purpose="login",
                    challenge_id=challenge_record.id,
                )

            else:
                self.db.commit()

            return {
                "requires_two_factor": True,
                "challenge_token": challenge_token,
                "method": two_factor_record.method,
                "expires_in": (
                    settings.TWO_FACTOR_LOGIN_CHALLENGE_EXPIRE_MINUTES * 60
                ),
            }

        except Exception:
            self.db.rollback()
            raise

    def verify_two_factor_login_challengeMB(
        self,
        challenge_token: str,
        code: str | None = None,
        recovery_code: str | None = None,
        device_name: str | None = None,
        ip_address: str | None = None,
    ):

        if bool(code) == bool(recovery_code):
            raise LoginChallengeInvalidErrorMB(
                "Provide either a verification code or a recovery code"
            )

        challenge_hash = self.hash_login_challengeMB(
            challenge_token
        )

        try:
            challenge_record = self.otp_repository.get_login_challengeMB(
                challenge_hash
            )

            if not challenge_record:
                raise LoginChallengeInvalidErrorMB(
                    "Login challenge is invalid, expired, or already used"
                )

            user = self.user_repository.get_user_by_idMB(
                challenge_record.user_id
            )

            if not user or not user.is_active or user.is_locked:
                raise LoginChallengeInvalidErrorMB(
                    "Login challenge is invalid"
                )

            two_factor_record = (
                self.two_factor_repository.get_user_two_factorMB(
                    user.id,
                    lock=True,
                )
            )

            if not two_factor_record or not two_factor_record.is_enabled:
                raise LoginChallengeInvalidErrorMB(
                    "Two-factor authentication is not enabled"
                )

            if recovery_code:

                self.two_factor_service.verify_recovery_codeMB(
                    user_id=user.id,
                    recovery_code=recovery_code,
                    commit=False,
                )

            elif two_factor_record.method == "totp":

                self.two_factor_service.verify_totpMB(
                    user_id=user.id,
                    verification_code=code,
                )

            elif two_factor_record.method == "email":

                self.two_factor_service.verify_email_otpMB(
                    user=user,
                    verification_code=code,
                    purpose="login",
                    challenge_id=challenge_record.id,
                    commit=False,
                )

            else:
                raise TwoFactorMethodErrorMB(
                    "Unsupported two-factor method"
                )

            self.otp_repository.mark_otp_as_usedMB(
                challenge_record
            )

            session_tokens = self.create_authenticated_sessionMB(
                user=user,
                device_name=device_name,
                ip_address=ip_address,
                commit=False,
            )

            self.db.commit()

            return session_tokens

        except Exception:
            self.db.rollback()
            raise

    def login_userMB(
        self,
        email: str,
        password: str,
        device_name: str | None = None,
        ip_address: str | None = None,
    ):

        user = self.authenticate_userMB(
            email,
            password,
        )

        return self.create_two_factor_login_challengeMB(
            user=user,
            device_name=device_name,
            ip_address=ip_address,
        )

    def create_authenticated_sessionMB(
        self,
        user: UserModelMB,
        device_name: str | None = None,
        ip_address: str | None = None,
        commit: bool = True,
    ):

        if not user.is_active:
            raise InactiveUserErrorMB(
                "Account is inactive"
            )

        try:
            session_record = self.session_service.create_user_sessionMB(
                user_id=user.id,
                device_name=device_name,
                ip_address=ip_address,
            )

            token_family_id = str(uuid.uuid4())

            access_token = create_access_tokenMB(
                user.id,
                session_id=session_record.session_key,
            )

            refresh_token, jti = create_refresh_tokenMB(
                user.id,
                session_id=session_record.session_key,
                token_family_id=token_family_id,
            )

            expires_at = datetime.now(timezone.utc) + timedelta(
                days=settings.REFRESH_TOKEN_EXPIRE_DAYS
            )

            self.auth_repository.create_refresh_token_recordMB(
                user_id=user.id,
                token_hash=hash_refresh_tokenMB(refresh_token),
                jti=jti,
                expires_at=expires_at,
                device_name=device_name,
                ip_address=ip_address,
                session_id=session_record.session_key,
                token_family_id=token_family_id,
            )

            if commit:
                self.db.commit()

            else:
                self.db.flush()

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

    def refresh_user_access_tokenMB(
        self,
        refresh_token: str,
    ):

        payload = decode_access_tokenMB(refresh_token)

        if payload.get("type") != "refresh":
            raise InvalidTokenErrorMB(
                "Refresh token required"
            )

        jti = payload.get("jti")

        if not isinstance(jti, str) or not jti:
            raise InvalidTokenErrorMB(
                "Token identifier missing"
            )

        record = self.auth_repository.get_refresh_token_by_jtiMB(
            jti
        )

        if not record:
            raise InvalidTokenErrorMB(
                "Refresh token not found"
            )

        if not verify_refresh_tokenMB(
            refresh_token,
            record.token_hash,
        ):
            raise InvalidTokenErrorMB(
                "Invalid refresh token"
            )

        if str(payload.get("sub")) != str(record.user_id):
            raise InvalidTokenErrorMB(
                "Token subject mismatch"
            )

        try:
            if record.revoked_at is not None:

                if record.token_family_id:
                    self.auth_repository.revoke_refresh_tokens_by_familyMB(
                        record.token_family_id
                    )

                elif record.session_id:
                    self.auth_repository.revoke_refresh_tokens_by_sessionMB(
                        record.session_id
                    )

                else:
                    self.auth_repository.revoke_all_user_refresh_tokensMB(
                        record.user_id
                    )

                if record.session_id:

                    session_record = (
                        self.session_service.session_repository
                        .get_session_by_keyMB(
                            record.session_id,
                            lock=True,
                        )
                    )

                    if session_record:
                        self.session_service.session_repository.revoke_sessionMB(
                            session_record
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

            session_record = None

            if record.session_id:

                session_record = self.session_service.get_active_sessionMB(
                    record.session_id,
                    user_id=user.id,
                    lock=True,
                )

                if not session_record:
                    raise RevokedTokenErrorMB(
                        "User session is no longer active"
                    )

            else:

                session_record = self.session_service.create_user_sessionMB(
                    user_id=user.id,
                    device_name=record.device_name,
                    ip_address=record.ip_address,
                )

                record.session_id = session_record.session_key

            token_family_id = (
                record.token_family_id or str(uuid.uuid4())
            )

            record.token_family_id = token_family_id

            token_session_id = payload.get("sid")

            if (
                token_session_id is not None
                and token_session_id != record.session_id
            ):
                raise InvalidTokenErrorMB(
                    "Refresh token session mismatch"
                )

            payload_family_id = payload.get("family_id")

            if (
                payload_family_id is not None
                and payload_family_id != token_family_id
            ):
                raise InvalidTokenErrorMB(
                    "Refresh token family mismatch"
                )

            new_access_token = create_access_tokenMB(
                user.id,
                session_id=session_record.session_key,
            )

            new_refresh_token, new_jti = create_refresh_tokenMB(
                user.id,
                session_id=session_record.session_key,
                token_family_id=token_family_id,
            )

            expires_at = datetime.now(timezone.utc) + timedelta(
                days=settings.REFRESH_TOKEN_EXPIRE_DAYS
            )

            new_record = self.auth_repository.create_refresh_token_recordMB(
                user_id=user.id,
                token_hash=hash_refresh_tokenMB(new_refresh_token),
                jti=new_jti,
                expires_at=expires_at,
                device_name=record.device_name,
                ip_address=record.ip_address,
                session_id=session_record.session_key,
                token_family_id=token_family_id,
            )

            self.auth_repository.replace_refresh_tokenMB(
                record,
                new_record,
            )

            self.session_service.update_session_activityMB(
                session_record
            )

            self.db.commit()

            return {
                "access_token": new_access_token,
                "refresh_token": new_refresh_token,
                "token_type": "bearer",
                "expires_in": (
                    settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
                ),
            }

        except RevokedTokenErrorMB:
            raise

        except Exception:
            self.db.rollback()
            raise

    def logout_userMB(
        self,
        refresh_token: str,
    ):

        payload = decode_access_tokenMB(refresh_token)

        if payload.get("type") != "refresh":
            raise InvalidTokenErrorMB(
                "Refresh token required"
            )

        jti = payload.get("jti")

        if not isinstance(jti, str) or not jti:
            raise InvalidTokenErrorMB(
                "Token identifier missing"
            )

        record = self.auth_repository.get_refresh_token_by_jtiMB(
            jti
        )

        if not record:
            raise InvalidTokenErrorMB(
                "Refresh token not found"
            )

        if not verify_refresh_tokenMB(
            refresh_token,
            record.token_hash,
        ):
            raise InvalidTokenErrorMB(
                "Invalid refresh token"
            )

        if str(payload.get("sub")) != str(record.user_id):
            raise InvalidTokenErrorMB(
                "Token subject mismatch"
            )

        if record.revoked_at is not None:
            raise RevokedTokenErrorMB(
                "Token already revoked"
            )

        try:
            if record.session_id:

                session_record = (
                    self.session_service.session_repository
                    .get_session_by_keyMB(
                        record.session_id,
                        lock=True,
                    )
                )

                if session_record:
                    self.session_service.session_repository.revoke_sessionMB(
                        session_record
                    )

                self.auth_repository.revoke_refresh_tokens_by_sessionMB(
                    record.session_id
                )

            else:
                self.auth_repository.revoke_refresh_tokenMB(
                    record
                )

            self.db.commit()

            return True

        except Exception:
            self.db.rollback()
            raise

    def logout_all_user_sessionsMB(
        self,
        user_id: int,
    ):

        return self.session_service.revoke_all_user_sessionsMB(
            user_id
        )

    def validate_user_accessMB(
        self,
        access_token: str,
    ):

        payload = decode_access_tokenMB(access_token)

        if payload.get("type") != "access":
            raise InvalidTokenErrorMB(
                "Access token required"
            )

        try:
            user_id = int(payload["sub"])

        except (KeyError, ValueError, TypeError):
            raise InvalidTokenErrorMB(
                "Invalid token subject"
            )

        user = self.user_repository.get_user_by_idMB(
            user_id
        )

        if not user:
            raise UserNotFoundErrorMB("User not found")

        if not user.is_active:
            raise InactiveUserErrorMB(
                "Account is inactive"
            )

        if user.is_locked:
            raise LockedUserAccountErrorMB(
                "Account is locked"
            )

        session_id = payload.get("sid")

        if session_id is not None:

            session_record = self.session_service.get_active_sessionMB(
                session_id,
                user_id=user.id,
            )

            if not session_record:
                raise RevokedTokenErrorMB(
                    "User session is no longer active"
                )

        return user