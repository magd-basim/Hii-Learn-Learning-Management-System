from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from app_resource.core.config import settings
from app_resource.core.exceptions import UserNotFoundErrorMB
from app_resource.services.session_service import SessionServiceMB


@pytest.fixture
def session_serviceMB(monkeypatch):

    monkeypatch.setattr(
        settings,
        "REFRESH_TOKEN_EXPIRE_DAYS",
        7,
    )

    db = Mock()

    service = SessionServiceMB(db)

    service.session_repository = Mock()
    service.auth_repository = Mock()

    return service


def create_session_recordMB(
    user_id=10,
    session_key="test-session-key",
    revoked_at=None,
    expires_at=None,
):

    return SimpleNamespace(
        id=1,
        user_id=user_id,
        session_key=session_key,
        revoked_at=revoked_at,
        expires_at=(
            expires_at
            or datetime.now(timezone.utc)
            + timedelta(days=1)
        ),
    )


def test_create_user_session_successfullyMB(
    session_serviceMB,
):

    expected_session = create_session_recordMB()

    session_serviceMB.session_repository.create_user_sessionMB.return_value = (
        expected_session
    )

    result = session_serviceMB.create_user_sessionMB(
        user_id=10,
        device_name="Windows Desktop",
        ip_address="127.0.0.1",
    )

    assert result is expected_session

    call_arguments = (
        session_serviceMB.session_repository
        .create_user_sessionMB.call_args.kwargs
    )

    assert call_arguments["user_id"] == 10
    assert call_arguments["device_name"] == "Windows Desktop"
    assert call_arguments["ip_address"] == "127.0.0.1"

    assert call_arguments["session_key"]
    assert call_arguments["expires_at"] > datetime.now(timezone.utc)


def test_get_active_session_returns_sessionMB(
    session_serviceMB,
):

    session_record = create_session_recordMB()

    session_serviceMB.session_repository.get_session_by_keyMB.return_value = (
        session_record
    )

    result = session_serviceMB.get_active_sessionMB(
        session_key="test-session-key",
        user_id=10,
    )

    assert result is session_record


def test_get_active_session_returns_none_when_missingMB(
    session_serviceMB,
):

    session_serviceMB.session_repository.get_session_by_keyMB.return_value = (
        None
    )

    result = session_serviceMB.get_active_sessionMB(
        session_key="missing-session",
    )

    assert result is None


def test_get_active_session_rejects_revoked_sessionMB(
    session_serviceMB,
):

    session_record = create_session_recordMB(
        revoked_at=datetime.now(timezone.utc),
    )

    session_serviceMB.session_repository.get_session_by_keyMB.return_value = (
        session_record
    )

    result = session_serviceMB.get_active_sessionMB(
        session_key=session_record.session_key,
    )

    assert result is None


def test_get_active_session_rejects_expired_sessionMB(
    session_serviceMB,
):

    session_record = create_session_recordMB(
        expires_at=(
            datetime.now(timezone.utc)
            - timedelta(minutes=1)
        ),
    )

    session_serviceMB.session_repository.get_session_by_keyMB.return_value = (
        session_record
    )

    result = session_serviceMB.get_active_sessionMB(
        session_key=session_record.session_key,
    )

    assert result is None


def test_get_active_session_rejects_another_user_sessionMB(
    session_serviceMB,
):

    session_record = create_session_recordMB(
        user_id=20,
    )

    session_serviceMB.session_repository.get_session_by_keyMB.return_value = (
        session_record
    )

    result = session_serviceMB.get_active_sessionMB(
        session_key=session_record.session_key,
        user_id=10,
    )

    assert result is None


def test_get_active_session_supports_database_lockMB(
    session_serviceMB,
):

    session_record = create_session_recordMB()

    session_serviceMB.session_repository.get_session_by_keyMB.return_value = (
        session_record
    )

    result = session_serviceMB.get_active_sessionMB(
        session_key=session_record.session_key,
        lock=True,
    )

    assert result is session_record

    session_serviceMB.session_repository.get_session_by_keyMB.assert_called_once_with(
        session_record.session_key,
        lock=True,
    )


def test_get_user_sessionsMB(
    session_serviceMB,
):

    expected_sessions = [
        create_session_recordMB(),
        create_session_recordMB(
            session_key="another-session",
        ),
    ]

    session_serviceMB.session_repository.get_user_sessionsMB.return_value = (
        expected_sessions
    )

    result = session_serviceMB.get_user_sessionsMB(
        user_id=10,
    )

    assert result == expected_sessions

    session_serviceMB.session_repository.get_user_sessionsMB.assert_called_once_with(
        10
    )


def test_revoke_user_session_successfullyMB(
    session_serviceMB,
):

    session_record = create_session_recordMB()

    session_serviceMB.session_repository.get_session_by_keyMB.return_value = (
        session_record
    )

    result = session_serviceMB.revoke_user_sessionMB(
        user_id=10,
        session_key=session_record.session_key,
    )

    assert result is True

    session_serviceMB.session_repository.revoke_sessionMB.assert_called_once_with(
        session_record
    )

    session_serviceMB.auth_repository.revoke_refresh_tokens_by_sessionMB.assert_called_once_with(
        session_record.session_key
    )

    session_serviceMB.db.commit.assert_called_once()


def test_revoke_user_session_rejects_missing_sessionMB(
    session_serviceMB,
):

    session_serviceMB.session_repository.get_session_by_keyMB.return_value = (
        None
    )

    with pytest.raises(UserNotFoundErrorMB):

        session_serviceMB.revoke_user_sessionMB(
            user_id=10,
            session_key="missing-session",
        )

    session_serviceMB.db.rollback.assert_called_once()


def test_revoke_user_session_rejects_another_user_sessionMB(
    session_serviceMB,
):

    session_record = create_session_recordMB(
        user_id=20,
    )

    session_serviceMB.session_repository.get_session_by_keyMB.return_value = (
        session_record
    )

    with pytest.raises(UserNotFoundErrorMB):

        session_serviceMB.revoke_user_sessionMB(
            user_id=10,
            session_key=session_record.session_key,
        )

    session_serviceMB.session_repository.revoke_sessionMB.assert_not_called()

    session_serviceMB.auth_repository.revoke_refresh_tokens_by_sessionMB.assert_not_called()

    session_serviceMB.db.rollback.assert_called_once()


def test_revoke_user_session_rolls_back_on_database_failureMB(
    session_serviceMB,
):

    session_record = create_session_recordMB()

    session_serviceMB.session_repository.get_session_by_keyMB.return_value = (
        session_record
    )

    session_serviceMB.auth_repository.revoke_refresh_tokens_by_sessionMB.side_effect = (
        RuntimeError("Database failure")
    )

    with pytest.raises(RuntimeError):

        session_serviceMB.revoke_user_sessionMB(
            user_id=10,
            session_key=session_record.session_key,
        )

    session_serviceMB.db.rollback.assert_called_once()


def test_revoke_all_user_sessions_successfullyMB(
    session_serviceMB,
):

    result = session_serviceMB.revoke_all_user_sessionsMB(
        user_id=10,
    )

    assert result is True

    session_serviceMB.session_repository.revoke_all_user_sessionsMB.assert_called_once_with(
        10
    )

    session_serviceMB.auth_repository.revoke_all_user_refresh_tokensMB.assert_called_once_with(
        10
    )

    session_serviceMB.db.commit.assert_called_once()


def test_revoke_all_user_sessions_rolls_back_on_failureMB(
    session_serviceMB,
):

    session_serviceMB.auth_repository.revoke_all_user_refresh_tokensMB.side_effect = (
        RuntimeError("Database failure")
    )

    with pytest.raises(RuntimeError):

        session_serviceMB.revoke_all_user_sessionsMB(
            user_id=10,
        )

    session_serviceMB.db.rollback.assert_called_once()


def test_update_session_activityMB(
    session_serviceMB,
):

    session_record = create_session_recordMB()

    session_serviceMB.update_session_activityMB(
        session_record
    )

    session_serviceMB.session_repository.update_session_activityMB.assert_called_once_with(
        session_record
    )