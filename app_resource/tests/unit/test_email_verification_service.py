from datetime import datetime, timedelta, timezone

import pytest

from app_resource.core.config import settings
from app_resource.core.exceptions import (
    EmailAlreadyVerifiedErrorMB,
    EmailVerificationTokenExpiredErrorMB,
    EmailVerificationTokenInvalidErrorMB,
    EmailVerificationTokenUsedErrorMB,
    EmailVerificationResendWaitErrorMB,
)
from app_resource.models.user import UserModelMB
from app_resource.services.email_service import EmailServiceMB
from app_resource.services.email_verification_service import (
    EmailVerificationServiceMB,
)


@pytest.fixture
def verification_user(db_session):

    user = UserModelMB(
        username="verification_user",
        email="verification@example.com",
        hashed_password="hashed-password",
        first_name="Ahmed",
        last_name="Ali",
    )

    db_session.add(user)
    db_session.flush()
    db_session.refresh(user)

    return user


@pytest.fixture
def verification_service(db_session, monkeypatch):

    monkeypatch.setattr(
        settings,
        "EMAIL_VERIFICATION_RESEND_WAIT_SECONDS",
        0,
    )

    return EmailVerificationServiceMB(db_session)


def test_generate_verification_token(verification_service):

    first_token = verification_service.generate_verification_tokenMB()
    second_token = verification_service.generate_verification_tokenMB()

    assert isinstance(first_token, str)
    assert len(first_token) >= 32
    assert first_token != second_token


def test_hash_verification_token(verification_service):

    token = "sample-verification-token"

    first_hash = verification_service.hash_verification_tokenMB(token)
    second_hash = verification_service.hash_verification_tokenMB(token)

    assert first_hash == second_hash
    assert first_hash != token
    assert len(first_hash) == 64


def test_create_email_verification_request(
    verification_service,
    verification_user,
    monkeypatch,
):

    sent_emails = []

    def mock_send_email(self, recipient, token):

        sent_emails.append({
            "recipient": recipient,
            "token": token,
        })

    monkeypatch.setattr(
        EmailServiceMB,
        "send_verification_emailMB",
        mock_send_email,
    )

    result = verification_service.create_email_verification_requestMB(
        verification_user
    )

    assert result["is_verified"] is False
    assert result["message"] == "Verification email sent"

    assert len(sent_emails) == 1
    assert sent_emails[0]["recipient"] == verification_user.email

    token_hash = verification_service.hash_verification_tokenMB(
        sent_emails[0]["token"]
    )

    record = (
        verification_service.token_repository
        .get_verification_token_by_hashMB(token_hash)
    )

    assert record is not None
    assert record.user_id == verification_user.id
    assert record.used_at is None


def test_create_verification_request_for_verified_user(
    verification_service,
    verification_user,
):

    verification_user.is_verified = True

    with pytest.raises(EmailAlreadyVerifiedErrorMB):

        verification_service.create_email_verification_requestMB(
            verification_user
        )


def test_email_verification_resend_wait(
    verification_service,
    verification_user,
    monkeypatch,
):

    monkeypatch.setattr(
        settings,
        "EMAIL_VERIFICATION_RESEND_WAIT_SECONDS",
        60,
    )

    record = (
        verification_service.token_repository
        .create_verification_tokenMB(
            user_id=verification_user.id,
            token_hash="a" * 64,
            expires_at=datetime.now(timezone.utc) + timedelta(minutes=10),
        )
    )

    verification_service.db.flush()

    with pytest.raises(EmailVerificationResendWaitErrorMB):

        verification_service.create_email_verification_requestMB(
            verification_user
        )


def test_validate_invalid_verification_token(
    verification_service,
):

    with pytest.raises(EmailVerificationTokenInvalidErrorMB):

        verification_service.validate_email_verification_tokenMB(
            "invalid-verification-token"
        )


def test_validate_expired_verification_token(
    verification_service,
    verification_user,
):

    token = verification_service.generate_verification_tokenMB()

    token_hash = verification_service.hash_verification_tokenMB(token)

    verification_service.token_repository.create_verification_tokenMB(
        user_id=verification_user.id,
        token_hash=token_hash,
        expires_at=datetime.now(timezone.utc) - timedelta(minutes=5),
    )

    verification_service.db.flush()

    with pytest.raises(EmailVerificationTokenExpiredErrorMB):

        verification_service.validate_email_verification_tokenMB(token)


def test_validate_used_verification_token(
    verification_service,
    verification_user,
):

    token = verification_service.generate_verification_tokenMB()

    token_hash = verification_service.hash_verification_tokenMB(token)

    record = (
        verification_service.token_repository
        .create_verification_tokenMB(
            user_id=verification_user.id,
            token_hash=token_hash,
            expires_at=datetime.now(timezone.utc) + timedelta(minutes=10),
        )
    )

    record.used_at = datetime.now(timezone.utc)

    verification_service.db.flush()

    with pytest.raises(EmailVerificationTokenUsedErrorMB):

        verification_service.validate_email_verification_tokenMB(token)


def test_verify_user_email_successfully(
    verification_service,
    verification_user,
    monkeypatch,
):

    sent_emails = []

    def mock_send_email(self, recipient, token):

        sent_emails.append(token)

    monkeypatch.setattr(
        EmailServiceMB,
        "send_verification_emailMB",
        mock_send_email,
    )

    verification_service.create_email_verification_requestMB(
        verification_user
    )

    token = sent_emails[0]

    result = verification_service.verify_user_emailMB(token)

    assert result["is_verified"] is True
    assert result["message"] == "Email verified successfully"
    assert verification_user.is_verified is True

    token_hash = verification_service.hash_verification_tokenMB(token)

    record = (
        verification_service.token_repository
        .get_verification_token_by_hashMB(token_hash)
    )

    assert record is not None
    assert record.used_at is not None


def test_resend_verification_email(
    verification_service,
    verification_user,
    monkeypatch,
):

    sent_emails = []

    def mock_send_email(self, recipient, token):

        sent_emails.append(token)

    monkeypatch.setattr(
        EmailServiceMB,
        "send_verification_emailMB",
        mock_send_email,
    )

    verification_service.create_email_verification_requestMB(
        verification_user
    )

    old_token = sent_emails[0]

    result = verification_service.resend_verification_emailMB(
        verification_user
    )

    assert result["is_verified"] is False
    assert len(sent_emails) == 2

    old_hash = verification_service.hash_verification_tokenMB(old_token)

    old_record = (
        verification_service.token_repository
        .get_verification_token_by_hashMB(old_hash)
    )

    assert old_record.used_at is not None

    new_hash = verification_service.hash_verification_tokenMB(
        sent_emails[1]
    )

    new_record = (
        verification_service.token_repository
        .get_verification_token_by_hashMB(new_hash)
    )

    assert new_record is not None
    assert new_record.used_at is None