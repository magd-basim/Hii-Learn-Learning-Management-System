from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from app_resource.services.session_service import SessionServiceMB


@pytest.fixture
def session_service_deviceMB():

    db = Mock()

    service = SessionServiceMB(db)

    service.session_repository = Mock()
    service.auth_repository = Mock()

    return service


@pytest.mark.parametrize(
    "user_agent, expected_type",
    [
        ("Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "desktop"),
        ("Mozilla/5.0 (iPhone; CPU iPhone OS)", "mobile"),
        ("Mozilla/5.0 (Linux; Android 13; Mobile)", "mobile"),
        ("Mozilla/5.0 (iPad; CPU OS)", "tablet"),
        (None, "unknown"),
    ],
)
def test_detect_device_typeMB(
    session_service_deviceMB,
    user_agent,
    expected_type,
):

    result = session_service_deviceMB.detect_device_typeMB(
        user_agent
    )

    assert result == expected_type


def test_create_user_session_saves_device_detailsMB(
    session_service_deviceMB,
):

    expected_session = SimpleNamespace(
        session_key="test-session",
    )

    session_service_deviceMB.session_repository.create_user_sessionMB.return_value = (
        expected_session
    )

    result = session_service_deviceMB.create_user_sessionMB(
        user_id=10,
        device_name="Windows Browser",
        user_agent="Mozilla/5.0 (Windows NT 10.0)",
        ip_address="127.0.0.1",
    )

    assert result is expected_session

    arguments = (
        session_service_deviceMB.session_repository
        .create_user_sessionMB.call_args.kwargs
    )

    assert arguments["device_type"] == "desktop"
    assert arguments["user_agent"] == "Mozilla/5.0 (Windows NT 10.0)"
    assert arguments["device_name"] == "Windows Browser"
    assert arguments["ip_address"] == "127.0.0.1"


def test_create_user_session_keeps_old_device_name_compatibilityMB(
    session_service_deviceMB,
):

    session_service_deviceMB.create_user_sessionMB(
        user_id=10,
        device_name="Mozilla/5.0 (iPhone; Mobile)",
        ip_address="127.0.0.1",
    )

    arguments = (
        session_service_deviceMB.session_repository
        .create_user_sessionMB.call_args.kwargs
    )

    assert arguments["user_agent"] == (
        "Mozilla/5.0 (iPhone; Mobile)"
    )

    assert arguments["device_type"] == "mobile"


def test_revoke_other_sessions_keeps_current_sessionMB(
    session_service_deviceMB,
):

    current_session = SimpleNamespace(
        session_key="current-session",
    )

    first_other_session = SimpleNamespace(
        session_key="other-session-1",
    )

    second_other_session = SimpleNamespace(
        session_key="other-session-2",
    )

    session_service_deviceMB.session_repository.get_user_sessionsMB.return_value = [
        current_session,
        first_other_session,
        second_other_session,
    ]

    result = session_service_deviceMB.revoke_other_user_sessionsMB(
        user_id=10,
        current_session_key="current-session",
    )

    assert result == 2

    session_service_deviceMB.session_repository.revoke_sessionMB.assert_any_call(
        first_other_session
    )

    session_service_deviceMB.session_repository.revoke_sessionMB.assert_any_call(
        second_other_session
    )

    session_service_deviceMB.auth_repository.revoke_refresh_tokens_by_sessionMB.assert_any_call(
        "other-session-1"
    )

    session_service_deviceMB.auth_repository.revoke_refresh_tokens_by_sessionMB.assert_any_call(
        "other-session-2"
    )

    session_service_deviceMB.session_repository.revoke_sessionMB.assert_not_called_with(
        current_session
    )

    session_service_deviceMB.auth_repository.revoke_refresh_tokens_by_sessionMB.assert_not_called_with(
        "current-session"
    )

    session_service_deviceMB.db.commit.assert_called_once()


def test_revoke_other_sessions_rolls_back_on_failureMB(
    session_service_deviceMB,
):

    other_session = SimpleNamespace(
        session_key="other-session",
    )

    session_service_deviceMB.session_repository.get_user_sessionsMB.return_value = [
        other_session,
    ]

    session_service_deviceMB.auth_repository.revoke_refresh_tokens_by_sessionMB.side_effect = (
        RuntimeError("Database failure")
    )

    with pytest.raises(RuntimeError):

        session_service_deviceMB.revoke_other_user_sessionsMB(
            user_id=10,
            current_session_key="current-session",
        )

    session_service_deviceMB.db.rollback.assert_called_once()
    session_service_deviceMB.db.commit.assert_not_called()