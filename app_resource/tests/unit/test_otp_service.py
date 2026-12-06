from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from app_resource.core.config import settings
from app_resource.core.exceptions import OTPResendWaitErrorMB
from app_resource.services.otp_service import OTPServiceMB


@pytest.fixture
def otp_service():

    db = MagicMock()

    service = OTPServiceMB(db)

    service.otp_repository = MagicMock()
    service.email_service = MagicMock()

    return service


def test_generate_otp_returns_six_digits(otp_service):

    code = otp_service.generate_otpMB()

    assert isinstance(code, str)
    assert len(code) == 6
    assert code.isdigit()


def test_hash_otp_is_consistent(otp_service):

    first_hash = otp_service.hash_otpMB(
        user_id=10,
        purpose="login",
        code="123456",
    )

    second_hash = otp_service.hash_otpMB(
        user_id=10,
        purpose="login",
        code="123456",
    )

    assert first_hash == second_hash
    assert len(first_hash) == 64


def test_hash_otp_changes_with_user_id(otp_service):

    first_hash = otp_service.hash_otpMB(
        user_id=10,
        purpose="login",
        code="123456",
    )

    second_hash = otp_service.hash_otpMB(
        user_id=20,
        purpose="login",
        code="123456",
    )

    assert first_hash != second_hash


def test_create_and_send_otp_successfully(
    otp_service,
    monkeypatch,
):

    user = SimpleNamespace(
        id=10,
        email="student@example.com",
    )

    created_record = SimpleNamespace(id=1)

    otp_service.otp_repository.get_latest_otp_for_resendMB.return_value = (
        None
    )

    otp_service.otp_repository.create_otp_codeMB.return_value = (
        created_record
    )

    monkeypatch.setattr(
        otp_service,
        "generate_otpMB",
        lambda: "123456",
    )

    result = otp_service.create_and_send_otpMB(
        user=user,
        purpose="login",
    )

    assert result is created_record

    otp_service.email_service.send_otp_emailMB.assert_called_once_with(
        recipient="student@example.com",
        code="123456",
        expire_minutes=settings.TWO_FACTOR_CODE_EXPIRE_MINUTES,
    )

    otp_service.db.commit.assert_called_once()


def test_create_otp_rolls_back_when_email_fails(
    otp_service,
    monkeypatch,
):

    user = SimpleNamespace(
        id=10,
        email="student@example.com",
    )

    otp_service.otp_repository.get_latest_otp_for_resendMB.return_value = (
        None
    )

    otp_service.otp_repository.create_otp_codeMB.return_value = (
        SimpleNamespace(id=1)
    )

    monkeypatch.setattr(
        otp_service,
        "generate_otpMB",
        lambda: "123456",
    )

    otp_service.email_service.send_otp_emailMB.side_effect = (
        RuntimeError("SMTP failure")
    )

    with pytest.raises(RuntimeError):

        otp_service.create_and_send_otpMB(
            user=user,
            purpose="login",
        )

    otp_service.db.rollback.assert_called_once()
    otp_service.db.commit.assert_not_called()


def test_create_otp_respects_resend_wait(
    otp_service,
):

    user = SimpleNamespace(
        id=10,
        email="student@example.com",
    )

    latest_record = SimpleNamespace(
        created_at=datetime.now(timezone.utc),
    )

    otp_service.otp_repository.get_latest_otp_for_resendMB.return_value = (
        latest_record
    )

    with pytest.raises(OTPResendWaitErrorMB):

        otp_service.create_and_send_otpMB(
            user=user,
            purpose="login",
        )

    otp_service.otp_repository.create_otp_codeMB.assert_not_called()
    otp_service.email_service.send_otp_emailMB.assert_not_called()