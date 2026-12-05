
import base64
import hashlib
import hmac
import io
import secrets

import pyotp
import qrcode

from datetime import datetime, timezone

from cryptography.fernet import Fernet, InvalidToken
from sqlalchemy.orm import Session

from app_resource.core.config import settings
from app_resource.core.exceptions import (
    TwoFactorAlreadyEnabledErrorMB,
    TwoFactorNotEnabledErrorMB,
    TwoFactorMethodErrorMB,
    TwoFactorConfigurationErrorMB,
    OTPInvalidErrorMB,
    RecoveryCodeInvalidErrorMB,
)
from app_resource.repositories.two_factor_repository import (
    TwoFactorRepositoryMB,
)
from app_resource.services.otp_service import OTPServiceMB


class TwoFactorServiceMB:

    def __init__(self, db: Session):

        self.db = db
        self.two_factor_repository = TwoFactorRepositoryMB(db)
        self.otp_service = OTPServiceMB(db)

    def get_fernetMB(self):

        encryption_key = settings.TWO_FACTOR_ENCRYPTION_KEY

        if not encryption_key:
            raise TwoFactorConfigurationErrorMB(
                "Two-factor encryption key is not configured"
            )

        try:
            return Fernet(
                encryption_key.get_secret_value().encode("utf-8")
            )

        except Exception as exc:
            raise TwoFactorConfigurationErrorMB(
                "Invalid two-factor encryption key"
            ) from exc

    def encrypt_totp_secretMB(self, secret: str):

        encrypted_secret = self.get_fernetMB().encrypt(
            secret.encode("utf-8")
        )

        return encrypted_secret.decode("utf-8")

    def decrypt_totp_secretMB(self, encrypted_secret: str):

        try:
            decrypted_secret = self.get_fernetMB().decrypt(
                encrypted_secret.encode("utf-8")
            )

            return decrypted_secret.decode("utf-8")

        except InvalidToken as exc:
            raise TwoFactorConfigurationErrorMB(
                "Unable to decrypt TOTP secret"
            ) from exc

    def begin_disable_email_setupMB(self, user):

        record = self.two_factor_repository.get_user_two_factorMB(
            user.id
        )

        if not record or not record.is_enabled:
            raise TwoFactorNotEnabledErrorMB(
                "Two-factor authentication is not enabled"
            )

        if record.method != "email":
            raise TwoFactorMethodErrorMB(
                "Email OTP is not the configured method"
            )

        return self.otp_service.create_and_send_otpMB(
            user=user,
            purpose="disable_2fa",
        )

    def generate_totp_setupMB(self, user):

        existing_record = (
            self.two_factor_repository.get_user_two_factorMB(
                user.id
            )
        )

        if existing_record and existing_record.is_enabled:
            raise TwoFactorAlreadyEnabledErrorMB(
                "Two-factor authentication is already enabled"
            )

        secret = pyotp.random_base32()

        encrypted_secret = self.encrypt_totp_secretMB(
            secret
        )

        try:
            if existing_record:
                self.two_factor_repository.update_two_factorMB(
                    existing_record,
                    {
                        "method": "totp",
                        "secret_encrypted": encrypted_secret,
                        "is_enabled": False,
                        "enabled_at": None,
                        "last_totp_counter": None,
                    },
                )
            else:
                self.two_factor_repository.create_two_factorMB(
                    user_id=user.id,
                    method="totp",
                    secret_encrypted=encrypted_secret,
                )

            self.db.commit()

        except Exception:
            self.db.rollback()
            raise

        provisioning_uri = pyotp.TOTP(
            secret
        ).provisioning_uri(
            name=user.email,
            issuer_name=settings.APP_NAME,
        )

        qr_image = qrcode.make(provisioning_uri)

        image_buffer = io.BytesIO()

        qr_image.save(
            image_buffer,
            format="PNG",
        )

        qr_base64 = base64.b64encode(
            image_buffer.getvalue()
        ).decode("utf-8")

        return {
            "secret": secret,
            "provisioning_uri": provisioning_uri,
            "qr_code": f"data:image/png;base64,{qr_base64}",
        }

    def begin_email_setupMB(self, user):

        existing_record = (
            self.two_factor_repository.get_user_two_factorMB(
                user.id
            )
        )

        if existing_record and existing_record.is_enabled:
            raise TwoFactorAlreadyEnabledErrorMB(
                "Two-factor authentication is already enabled"
            )

        try:
            if existing_record:
                self.two_factor_repository.update_two_factorMB(
                    existing_record,
                    {
                        "method": "email",
                        "secret_encrypted": None,
                        "is_enabled": False,
                        "enabled_at": None,
                        "last_totp_counter": None,
                    },
                )
            else:
                self.two_factor_repository.create_two_factorMB(
                    user_id=user.id,
                    method="email",
                )

            self.db.commit()

        except Exception:
            self.db.rollback()
            raise

        self.otp_service.create_and_send_otpMB(
            user=user,
            purpose="enable_2fa",
        )

        return {
            "message": "Verification code sent to your email"
        }

    def generate_recovery_codesMB(self, user_id: int):

        plain_codes = [
            secrets.token_urlsafe(9)
            for _ in range(settings.TWO_FACTOR_RECOVERY_CODE_COUNT)
        ]

        secret = settings.EMAIL_OTP_SECRET.get_secret_value()

        code_hashes = []

        for code in plain_codes:

            code_hash = hmac.new(
                secret.encode("utf-8"),
                f"recovery:{user_id}:{code}".encode("utf-8"),
                hashlib.sha256,
            ).hexdigest()

            code_hashes.append(code_hash)

        self.two_factor_repository.delete_user_recovery_codesMB(
            user_id
        )

        self.two_factor_repository.create_recovery_codesMB(
            user_id=user_id,
            code_hashes=code_hashes,
        )

        return plain_codes

    def enable_two_factorMB(
        self,
        user,
        verification_code: str,
    ):

        record = self.two_factor_repository.get_user_two_factorMB(
            user.id,
            lock=True,
        )

        if not record:
            raise TwoFactorNotEnabledErrorMB(
                "Two-factor setup has not been started"
            )

        if record.is_enabled:
            raise TwoFactorAlreadyEnabledErrorMB(
                "Two-factor authentication is already enabled"
            )

        if record.method == "email":

            self.otp_service.verify_otpMB(
                user_id=user.id,
                purpose="enable_2fa",
                code=verification_code,
            )

        elif record.method == "totp":

            if not record.secret_encrypted:
                raise TwoFactorConfigurationErrorMB(
                    "TOTP secret is missing"
                )

            self.verify_totp_codeMB(
                record,
                verification_code,
            )

        else:
            raise TwoFactorMethodErrorMB(
                "Unsupported two-factor method"
            )

        try:
            self.two_factor_repository.update_two_factorMB(
                record,
                {
                    "is_enabled": True,
                    "enabled_at": datetime.now(timezone.utc),
                },
            )

            recovery_codes = self.generate_recovery_codesMB(
                user.id
            )

            self.db.commit()

            return {
                "message": "Two-factor authentication enabled",
                "recovery_codes": recovery_codes,
            }

        except Exception:
            self.db.rollback()
            raise

    def verify_totp_codeMB(
        self,
        record,
        verification_code: str,
    ):

        if not record.secret_encrypted:
            raise TwoFactorConfigurationErrorMB(
                "TOTP secret is missing"
            )

        secret = self.decrypt_totp_secretMB(
            record.secret_encrypted
        )

        totp = pyotp.TOTP(secret)

        now = datetime.now(timezone.utc)

        current_counter = totp.timecode(now)

        last_counter = record.last_totp_counter

        for counter in (
            current_counter - 1,
            current_counter,
            current_counter + 1,
        ):

            if counter < 0:
                continue

            expected_code = totp.generate_otp(counter)

            if not hmac.compare_digest(
                expected_code,
                verification_code,
            ):
                continue

            if last_counter is not None and counter <= last_counter:
                raise OTPInvalidErrorMB(
                    "Authenticator code has already been used"
                )

            record.last_totp_counter = counter

            return True

        raise OTPInvalidErrorMB(
            "Invalid authenticator code"
        )

    def verify_totpMB(
        self,
        user_id: int,
        verification_code: str,
    ):

        record = self.two_factor_repository.get_user_two_factorMB(
            user_id,
            lock=True,
        )

        if not record or not record.is_enabled:
            raise TwoFactorNotEnabledErrorMB(
                "Two-factor authentication is not enabled"
            )

        if record.method != "totp" or not record.secret_encrypted:
            raise TwoFactorMethodErrorMB(
                "TOTP authentication is not configured"
            )

        return self.verify_totp_codeMB(
            record,
            verification_code,
        )

    def verify_email_otpMB(
        self,
        user,
        verification_code: str,
        purpose: str = "login",
        challenge_id: int | None = None,
        commit: bool = True,
    ):

        record = self.two_factor_repository.get_user_two_factorMB(
            user.id,
            lock=True,
        )

        if not record or not record.is_enabled:
            raise TwoFactorNotEnabledErrorMB(
                "Two-factor authentication is not enabled"
            )

        if record.method != "email":
            raise TwoFactorMethodErrorMB(
                "Email OTP is not the configured method"
            )

        return self.otp_service.verify_otpMB(
            user_id=user.id,
            purpose=purpose,
            code=verification_code,
            challenge_id=challenge_id,
            commit=commit,
        )

    def verify_recovery_codeMB(
        self,
        user_id: int,
        recovery_code: str,
        commit: bool = True,
    ):

        secret = settings.EMAIL_OTP_SECRET.get_secret_value()

        code_hash = hmac.new(
            secret.encode("utf-8"),
            f"recovery:{user_id}:{recovery_code}".encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

        record = self.two_factor_repository.get_recovery_codeMB(
            user_id=user_id,
            code_hash=code_hash,
        )

        if not record:
            raise RecoveryCodeInvalidErrorMB(
                "Invalid or already used recovery code"
            )

        try:
            self.two_factor_repository.mark_recovery_code_as_usedMB(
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

    def disable_two_factorMB(
        self,
        user,
        verification_code: str,
    ):

        record = self.two_factor_repository.get_user_two_factorMB(
            user.id,
            lock=True,
        )

        if not record or not record.is_enabled:
            raise TwoFactorNotEnabledErrorMB(
                "Two-factor authentication is not enabled"
            )

        if record.method == "totp":
            self.verify_totpMB(
                user_id=user.id,
                verification_code=verification_code,
            )

        elif record.method == "email":
            self.verify_email_otpMB(
                user=user,
                verification_code=verification_code,
                purpose="disable_2fa",
            )

        else:
            raise TwoFactorMethodErrorMB(
                "Unsupported two-factor method"
            )

        try:
            self.two_factor_repository.delete_user_recovery_codesMB(
                user.id
            )

            self.two_factor_repository.delete_two_factorMB(
                record
            )

            self.db.commit()

            return {
                "message": "Two-factor authentication disabled"
            }

        except Exception:
            self.db.rollback()
            raise

    def regenerate_recovery_codesMB(self, user):

        record = self.two_factor_repository.get_user_two_factorMB(
            user.id,
            lock=True,
        )

        if not record or not record.is_enabled:
            raise TwoFactorNotEnabledErrorMB(
                "Two-factor authentication is not enabled"
            )

        try:
            recovery_codes = self.generate_recovery_codesMB(
                user.id
            )

            self.db.commit()

            return {
                "recovery_codes": recovery_codes
            }

        except Exception:
            self.db.rollback()
            raise
