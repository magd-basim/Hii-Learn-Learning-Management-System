
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from app_resource.core.audit_middleware import (
    AuditMiddlewareMB,
)


@pytest.fixture
def audit_middlewareMB():

    return AuditMiddlewareMB(
        app=MagicMock(),
    )


@pytest.mark.parametrize(
    "method,path,status_code,expected_action",
    [
        (
            "POST",
            "/api/v1/auth/password/reset",
            401,
            "PASSWORD_RESET_FAILED",
        ),
        (
            "POST",
            "/api/v1/auth/password/change",
            401,
            "PASSWORD_CHANGE_FAILED",
        ),
        (
            "POST",
            "/api/v1/auth/email-verification/confirm",
            401,
            "EMAIL_VERIFICATION_OPERATION_FAILED",
        ),
        (
            "POST",
            "/api/v1/two-factor/enable",
            422,
            "TWO_FACTOR_OPERATION_FAILED",
        ),
        (
            "DELETE",
            "/api/v1/auth/sessions/session-123",
            404,
            "SESSION_MANAGEMENT_FAILED",
        ),
        (
            "GET",
            "/api/v1/auth/google/callback",
            401,
            "GOOGLE_LOGIN_FAILED",
        ),
        (
            "POST",
            "/api/v1/permissions/direct",
            422,
            "DIRECT_PERMISSION_OPERATION_FAILED",
        ),
        (
            "POST",
            "/api/v1/permissions/denials",
            422,
            "PERMISSION_DENIAL_OPERATION_FAILED",
        ),
        (
            "POST",
            "/api/v1/roles/assign",
            409,
            "ROLE_MANAGEMENT_FAILED",
        ),
    ],
)
def test_failed_operations_are_not_logged_as_completedMB(
    audit_middlewareMB,
    method,
    path,
    status_code,
    expected_action,
):

    request = SimpleNamespace(
        method=method,
        url=SimpleNamespace(
            path=path,
        ),
    )

    response = SimpleNamespace(
        status_code=status_code,
    )

    result = audit_middlewareMB.get_audit_actionMB(
        request,
        response,
    )

    assert result == expected_action


def test_forbidden_operation_keeps_permission_denial_eventMB(
    audit_middlewareMB,
):

    request = SimpleNamespace(
        method="POST",
        url=SimpleNamespace(
            path="/api/v1/permissions/direct",
        ),
    )

    response = SimpleNamespace(
        status_code=403,
    )

    result = audit_middlewareMB.get_audit_actionMB(
        request,
        response,
    )

    assert result == "PERMISSION_DENIAL"


def test_successful_password_reset_is_logged_as_completedMB(
    audit_middlewareMB,
):

    request = SimpleNamespace(
        method="POST",
        url=SimpleNamespace(
            path="/api/v1/auth/password/reset",
        ),
    )

    response = SimpleNamespace(
        status_code=200,
    )

    result = audit_middlewareMB.get_audit_actionMB(
        request,
        response,
    )

    assert result == "PASSWORD_RESET_COMPLETED"
