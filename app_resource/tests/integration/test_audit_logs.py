from app_resource.models.user import UserModelMB
from app_resource.services.audit_service import AuditServiceMB


def create_audit_test_userMB(
    db_session,
    username: str,
):

    user = UserModelMB(
        username=username,
        email=f"{username}@example.com",
        hashed_password="test-password-hash",
        first_name="Audit",
        last_name="Tester",
        is_active=True,
        is_verified=True,
    )

    db_session.add(user)
    db_session.flush()

    return user


def test_record_user_action_successfullyMB(db_session):

    audit_service = AuditServiceMB(db_session)

    audit_log = audit_service.record_user_actionMB(
        user_id=None,
        action="TEST_ACTION",
        resource_type="test_resource",
        resource_id=100,
        description="Audit integration test",
        ip_address="127.0.0.1",
    )

    assert audit_log.id is not None
    assert audit_log.action == "TEST_ACTION"
    assert audit_log.resource_type == "test_resource"
    assert audit_log.resource_id == "100"
    assert audit_log.description == "Audit integration test"
    assert audit_log.ip_address == "127.0.0.1"


def test_get_audit_logs_returns_created_logMB(db_session):

    audit_service = AuditServiceMB(db_session)

    audit_service.record_user_actionMB(
        user_id=None,
        action="AUDIT_QUERY_TEST",
        resource_type="test_resource",
        description="Query test",
    )

    audit_logs = audit_service.get_audit_logsMB(
        action="AUDIT_QUERY_TEST",
        resource_type="test_resource",
    )

    assert len(audit_logs) == 1
    assert audit_logs[0].action == "AUDIT_QUERY_TEST"


def test_sensitive_values_are_sanitizedMB(db_session):

    audit_service = AuditServiceMB(db_session)

    audit_log = audit_service.record_user_actionMB(
        user_id=None,
        action="SECURITY_TEST",
        description=(
            "password=my-secret-password "
            "access_token=my-access-token "
            "refresh_token=my-refresh-token "
            "otp=123456"
        ),
    )

    assert "my-secret-password" not in audit_log.description
    assert "my-access-token" not in audit_log.description
    assert "my-refresh-token" not in audit_log.description
    assert "123456" not in audit_log.description
    assert "[REDACTED]" in audit_log.description


def test_record_authentication_event_uses_authentication_resourceMB(
    db_session,
):

    audit_service = AuditServiceMB(db_session)

    audit_log = audit_service.record_authentication_eventMB(
        user_id=None,
        action="LOGIN_SUCCESS",
        description="User authenticated",
        ip_address="127.0.0.1",
    )

    assert audit_log.action == "LOGIN_SUCCESS"
    assert audit_log.resource_type == "authentication"


def test_get_user_audit_logs_returns_only_requested_userMB(
    db_session,
):

    first_user = create_audit_test_userMB(
        db_session,
        "audit_first_user",
    )

    second_user = create_audit_test_userMB(
        db_session,
        "audit_second_user",
    )

    audit_service = AuditServiceMB(db_session)

    audit_service.record_user_actionMB(
        user_id=first_user.id,
        action="USER_ACTION_ONE",
    )

    audit_service.record_user_actionMB(
        user_id=second_user.id,
        action="USER_ACTION_TWO",
    )

    logs = audit_service.get_user_audit_logsMB(
        user_id=first_user.id,
    )

    assert len(logs) == 1
    assert logs[0].user_id == first_user.id
    assert logs[0].action == "USER_ACTION_ONE"