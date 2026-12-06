
import uuid

from datetime import datetime, timedelta, timezone

import pytest

from app_resource.core.exceptions import (
    InvalidCurrentPasswordErrorMB,
    PasswordResetTokenExpiredErrorMB,
    PasswordResetTokenInvalidErrorMB,
    PasswordResetTokenUsedErrorMB,
)
from app_resource.core.security import (
    hash_passwordMB,
    verify_passwordMB,
)
from app_resource.models.user import UserModelMB
from app_resource.models.user_session import UserSessionModelMB
from app_resource.models.refresh_token import RefreshTokenModelMB
from app_resource.services.email_service import EmailServiceMB
from app_resource.services.password_reset_service import (
    PasswordResetServiceMB,
)


@pytest.fixture
def password_user(db_session):

    user = UserModelMB(
        username="password_user",
        email="password@example.com",
        hashed_password=hash_passwordMB("OldPassword123!"),
        first_name="Ahmed",
        last_name="Ali",
    )

    db_session.add(user)
    db_session.flush()
    db_session.refresh(user)

    return user


@pytest.fixture
def password_reset_service(db_session):

    return PasswordResetServiceMB(db_session)


def create_active_session_with_refresh_tokenMB(
    db_session,
    password_user,
):

    session_key = str(uuid.uuid4())

    session_record = UserSessionModelMB(
        user_id=password_user.id,
        session_key=session_key,
        device_name="Test Device",
        device_type="desktop",
        user_agent="Test Browser",
        ip_address="127.0.0.1",
        expires_at=datetime.now(timezone.utc) + timedelta(days=7),
    )

    db_session.add(session_record)
    db_session.flush()

    refresh_token_record = RefreshTokenModelMB(
        user_id=password_user.id,
        session_id=session_key,
        token_family_id=str(uuid.uuid4()),
        token_hash=uuid.uuid4().hex + uuid.uuid4().hex,
        jti=str(uuid.uuid4()),
        expires_at=datetime.now(timezone.utc) + timedelta(days=7),
    )

    db_session.add(refresh_token_record)
    db_session.flush()

    return session_record, refresh_token_record


def test_generate_password_reset_token(password_reset_service):

    first_token = (
        password_reset_service.generate_password_reset_tokenMB()
    )

    second_token = (
        password_reset_service.generate_password_reset_tokenMB()
    )

    assert isinstance(first_token, str)
    assert len(first_token) >= 32
    assert first_token != second_token


def test_hash_password_reset_token(password_reset_service):

    token = "sample-password-reset-token"

    first_hash = (
        password_reset_service.hash_password_reset_tokenMB(token)
    )

    second_hash = (
        password_reset_service.hash_password_reset_tokenMB(token)
    )

    assert first_hash == second_hash
    assert first_hash != token
    assert len(first_hash) == 64


def test_request_password_reset_for_unknown_email(
    password_reset_service,
    monkeypatch,
):

    sent_emails = []

    def mock_send_email(self, recipient, token):
        sent_emails.append(token)

    monkeypatch.setattr(
        EmailServiceMB,
        "send_password_reset_emailMB",
        mock_send_email,
    )

    result = password_reset_service.request_password_resetMB(
        "unknown@example.com"
    )

    assert "If the account exists" in result["message"]
    assert sent_emails == []


def test_request_password_reset_successfully(
    password_reset_service,
    password_user,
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
        "send_password_reset_emailMB",
        mock_send_email,
    )

    result = password_reset_service.request_password_resetMB(
        password_user.email
    )

    assert "If the account exists" in result["message"]
    assert len(sent_emails) == 1
    assert sent_emails[0]["recipient"] == password_user.email

    token_hash = (
        password_reset_service.hash_password_reset_tokenMB(
            sent_emails[0]["token"]
        )
    )

    record = (
        password_reset_service.token_repository
        .get_password_reset_tokenMB(token_hash)
    )

    assert record is not None
    assert record.user_id == password_user.id
    assert record.used_at is None


def test_validate_invalid_password_reset_token(
    password_reset_service,
):

    with pytest.raises(PasswordResetTokenInvalidErrorMB):
        password_reset_service.validate_password_reset_tokenMB(
            "invalid-password-reset-token"
        )


def test_validate_expired_password_reset_token(
    password_reset_service,
    password_user,
):

    token = (
        password_reset_service.generate_password_reset_tokenMB()
    )

    token_hash = (
        password_reset_service.hash_password_reset_tokenMB(token)
    )

    password_reset_service.token_repository.create_password_reset_tokenMB(
        user_id=password_user.id,
        token_hash=token_hash,
        expires_at=datetime.now(timezone.utc) - timedelta(minutes=5),
    )

    password_reset_service.db.flush()

    with pytest.raises(PasswordResetTokenExpiredErrorMB):
        password_reset_service.validate_password_reset_tokenMB(token)


def test_validate_used_password_reset_token(
    password_reset_service,
    password_user,
):

    token = (
        password_reset_service.generate_password_reset_tokenMB()
    )

    token_hash = (
        password_reset_service.hash_password_reset_tokenMB(token)
    )

    record = (
        password_reset_service.token_repository
        .create_password_reset_tokenMB(
            user_id=password_user.id,
            token_hash=token_hash,
            expires_at=datetime.now(timezone.utc) + timedelta(minutes=10),
        )
    )

    record.used_at = datetime.now(timezone.utc)
    password_reset_service.db.flush()

    with pytest.raises(PasswordResetTokenUsedErrorMB):
        password_reset_service.validate_password_reset_tokenMB(token)


def test_reset_user_password_successfully(
    password_reset_service,
    password_user,
    monkeypatch,
):

    sent_emails = []

    def mock_send_email(self, recipient, token):
        sent_emails.append(token)

    monkeypatch.setattr(
        EmailServiceMB,
        "send_password_reset_emailMB",
        mock_send_email,
    )

    password_reset_service.request_password_resetMB(
        password_user.email
    )

    result = password_reset_service.reset_user_passwordMB(
        token=sent_emails[0],
        new_password="NewPassword123!",
    )

    assert result["message"] == "Password reset successfully"

    assert verify_passwordMB(
        "NewPassword123!",
        password_user.hashed_password,
    )

    assert not verify_passwordMB(
        "OldPassword123!",
        password_user.hashed_password,
    )


def test_reset_password_revokes_all_sessions_and_refresh_tokens(
    password_reset_service,
    password_user,
    db_session,
    monkeypatch,
):

    sent_emails = []

    def mock_send_email(self, recipient, token):
        sent_emails.append(token)

    monkeypatch.setattr(
        EmailServiceMB,
        "send_password_reset_emailMB",
        mock_send_email,
    )

    password_reset_service.request_password_resetMB(
        password_user.email
    )

    session_record, refresh_token_record = (
        create_active_session_with_refresh_tokenMB(
            db_session,
            password_user,
        )
    )

    password_reset_service.reset_user_passwordMB(
        token=sent_emails[0],
        new_password="NewPassword123!",
    )

    db_session.refresh(session_record)
    db_session.refresh(refresh_token_record)

    assert session_record.revoked_at is not None
    assert refresh_token_record.revoked_at is not None


def test_change_authenticated_user_password_successfully(
    password_reset_service,
    password_user,
):

    result = password_reset_service.change_authenticated_user_passwordMB(
        user_id=password_user.id,
        current_password="OldPassword123!",
        new_password="NewPassword123!",
    )

    assert result["message"] == "Password changed successfully"

    assert verify_passwordMB(
        "NewPassword123!",
        password_user.hashed_password,
    )


def test_change_password_revokes_all_sessions_and_refresh_tokens(
    password_reset_service,
    password_user,
    db_session,
):

    session_record, refresh_token_record = (
        create_active_session_with_refresh_tokenMB(
            db_session,
            password_user,
        )
    )

    password_reset_service.change_authenticated_user_passwordMB(
        user_id=password_user.id,
        current_password="OldPassword123!",
        new_password="NewPassword123!",
    )

    db_session.refresh(session_record)
    db_session.refresh(refresh_token_record)

    assert session_record.revoked_at is not None
    assert refresh_token_record.revoked_at is not None


def test_change_password_with_wrong_current_password(
    password_reset_service,
    password_user,
):

    with pytest.raises(InvalidCurrentPasswordErrorMB):
        password_reset_service.change_authenticated_user_passwordMB(
            user_id=password_user.id,
            current_password="WrongPassword123!",
            new_password="NewPassword123!",
        )

    assert verify_passwordMB(
        "OldPassword123!",
        password_user.hashed_password,
    )
