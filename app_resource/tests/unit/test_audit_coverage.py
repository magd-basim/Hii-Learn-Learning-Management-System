from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from app_resource.core.audit_middleware import AuditMiddlewareMB


@pytest.fixture
def audit_middlewareMB():

    return AuditMiddlewareMB(
        app=MagicMock(),
    )


@pytest.mark.parametrize(
    "method, path, expected_action",
    [
        (
            "DELETE",
            "/api/v1/auth/sessions/session-123",
            "SESSION_REVOKED",
        ),
        (
            "POST",
            "/api/v1/auth/sessions/revoke-others",
            "OTHER_SESSIONS_REVOKED",
        ),
        (
            "POST",
            "/api/v1/auth/password/forgot",
            "PASSWORD_RESET_REQUESTED",
        ),
        (
            "POST",
            "/api/v1/auth/password/reset",
            "PASSWORD_RESET_COMPLETED",
        ),
        (
            "POST",
            "/api/v1/auth/password/change",
            "PASSWORD_CHANGED",
        ),
        (
            "POST",
            "/api/v1/auth/email-verification/send",
            "EMAIL_VERIFICATION_SENT",
        ),
        (
            "POST",
            "/api/v1/auth/email-verification/resend",
            "EMAIL_VERIFICATION_RESENT",
        ),
        (
            "POST",
            "/api/v1/auth/email-verification/confirm",
            "EMAIL_VERIFICATION_COMPLETED",
        ),
        (
            "POST",
            "/api/v1/two-factor/setup/totp",
            "TWO_FACTOR_TOTP_SETUP_STARTED",
        ),
        (
            "POST",
            "/api/v1/two-factor/setup/email",
            "TWO_FACTOR_EMAIL_SETUP_STARTED",
        ),
        (
            "POST",
            "/api/v1/two-factor/enable",
            "TWO_FACTOR_ENABLED",
        ),
        (
            "POST",
            "/api/v1/two-factor/disable",
            "TWO_FACTOR_DISABLED",
        ),
        (
            "POST",
            "/api/v1/two-factor/recovery-codes/regenerate",
            "RECOVERY_CODES_REGENERATED",
        ),
        (
            "DELETE",
            "/api/v1/auth/external-accounts/15",
            "EXTERNAL_ACCOUNT_UNLINKED",
        ),
    ],
)
def test_sensitive_operation_audit_actionMB(
    audit_middlewareMB,
    method,
    path,
    expected_action,
):

    request = SimpleNamespace(
        method=method,
        url=SimpleNamespace(path=path),
    )

    response = SimpleNamespace(
        status_code=200,
    )

    result = audit_middlewareMB.get_audit_actionMB(
        request,
        response,
    )

    assert result == expected_action


def test_failed_two_factor_operation_is_logged_as_permission_denial_only_for_403MB(
    audit_middlewareMB,
):

    request = SimpleNamespace(
        method="POST",
        url=SimpleNamespace(
            path="/api/v1/two-factor/enable"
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


def test_google_callback_success_is_loggedMB(
    audit_middlewareMB,
):

    request = SimpleNamespace(
        method="GET",
        url=SimpleNamespace(
            path="/api/v1/auth/google/callback"
        ),
    )

    response = SimpleNamespace(
        status_code=200,
    )

    result = audit_middlewareMB.get_audit_actionMB(
        request,
        response,
    )

    assert result == "GOOGLE_LOGIN_COMPLETED"