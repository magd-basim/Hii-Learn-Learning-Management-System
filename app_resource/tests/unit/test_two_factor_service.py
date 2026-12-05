from cryptography.fernet import Fernet
from pydantic import SecretStr
from app_resource.core.config import settings
from app_resource.core.exceptions import OTPInvalidErrorMB
from unittest.mock import Mock

import pyotp
import pytest

from app_resource.core.exceptions import (
    OTPInvalidErrorMB,
    TwoFactorNotEnabledErrorMB,
)
from app_resource.services.two_factor_service import (
    TwoFactorServiceMB,
)


def test_totp_secret_encryption_and_decryptionMB(
    monkeypatch,
):

    from cryptography.fernet import Fernet
    from pydantic import SecretStr
    from app_resource.core.config import settings

    monkeypatch.setattr(
        settings,
        "TWO_FACTOR_ENCRYPTION_KEY",
        SecretStr(Fernet.generate_key().decode()),
    )

    service = TwoFactorServiceMB(Mock())

    original_secret = pyotp.random_base32()

    encrypted_secret = service.encrypt_totp_secretMB(
        original_secret
    )

    decrypted_secret = service.decrypt_totp_secretMB(
        encrypted_secret
    )

    assert encrypted_secret != original_secret
    assert decrypted_secret == original_secret


def test_totp_verification_successMB(
    monkeypatch,
):

    from cryptography.fernet import Fernet
    from pydantic import SecretStr
    from app_resource.core.config import settings

    monkeypatch.setattr(
        settings,
        "TWO_FACTOR_ENCRYPTION_KEY",
        SecretStr(Fernet.generate_key().decode()),
    )

    service = TwoFactorServiceMB(Mock())

    secret = pyotp.random_base32()

    encrypted_secret = service.encrypt_totp_secretMB(
        secret
    )

    record = Mock()

    record.is_enabled = True
    record.method = "totp"
    record.secret_encrypted = encrypted_secret

    service.two_factor_repository.get_user_two_factorMB = (
        Mock(return_value=record)
    )

    current_code = pyotp.TOTP(secret).now()

    assert service.verify_totpMB(
        user_id=1,
        verification_code=current_code,
    ) is True


def test_totp_verification_fails_for_invalid_codeMB(
    monkeypatch,
):

    from cryptography.fernet import Fernet
    from pydantic import SecretStr
    from app_resource.core.config import settings

    monkeypatch.setattr(
        settings,
        "TWO_FACTOR_ENCRYPTION_KEY",
        SecretStr(Fernet.generate_key().decode()),
    )

    service = TwoFactorServiceMB(Mock())

    secret = pyotp.random_base32()

    record = Mock()

    record.is_enabled = True
    record.method = "totp"
    record.secret_encrypted = service.encrypt_totp_secretMB(
        secret
    )

    service.two_factor_repository.get_user_two_factorMB = (
        Mock(return_value=record)
    )

    with pytest.raises(OTPInvalidErrorMB):

        service.verify_totpMB(
            user_id=1,
            verification_code="000000",
        )


def test_totp_verification_requires_enabled_2faMB():

    service = TwoFactorServiceMB(Mock())

    service.two_factor_repository.get_user_two_factorMB = (
        Mock(return_value=None)
    )

    with pytest.raises(TwoFactorNotEnabledErrorMB):

        service.verify_totpMB(
            user_id=1,
            verification_code="123456",
        )

def test_totp_code_cannot_be_reusedMB(monkeypatch):

    monkeypatch.setattr(
        settings,
        "TWO_FACTOR_ENCRYPTION_KEY",
        SecretStr(Fernet.generate_key().decode()),
    )

    service = TwoFactorServiceMB(Mock())

    secret = pyotp.random_base32()

    record = Mock()
    record.is_enabled = True
    record.method = "totp"
    record.secret_encrypted = service.encrypt_totp_secretMB(secret)
    record.last_totp_counter = None

    code = pyotp.TOTP(secret).now()

    assert service.verify_totp_codeMB(
        record,
        code,
    ) is True

    with pytest.raises(OTPInvalidErrorMB):

        service.verify_totp_codeMB(
            record,
            code,
        )
def test_recovery_code_hash_is_not_plain_textMB(
    monkeypatch,
):

    from pydantic import SecretStr
    from app_resource.core.config import settings

    monkeypatch.setattr(
        settings,
        "EMAIL_OTP_SECRET",
        SecretStr("test-secret-for-unit-tests"),
    )

    service = TwoFactorServiceMB(Mock())

    service.two_factor_repository.delete_user_recovery_codesMB = Mock()

    service.two_factor_repository.create_recovery_codesMB = Mock()

    codes = service.generate_recovery_codesMB(
        user_id=1
    )

    saved_hashes = (
        service.two_factor_repository
        .create_recovery_codesMB.call_args.kwargs["code_hashes"]
    )

    assert len(codes) == settings.TWO_FACTOR_RECOVERY_CODE_COUNT
    assert len(saved_hashes) == len(codes)

    for code, code_hash in zip(codes, saved_hashes):
        assert code != code_hash
