from datetime import datetime, timedelta, timezone

import pytest

from app_resource.models.user import UserModelMB
from app_resource.schemas.role import RoleCreateSchemaMB
from app_resource.services.role_service import RoleServiceMB


def create_temporary_role_userMB(db_session):

    user = UserModelMB(
        username="temporary_role_user",
        email="temporary_role_user@example.com",
        hashed_password="test-password-hash",
        first_name="Temporary",
        last_name="Role",
        is_active=True,
        is_verified=True,
    )

    db_session.add(user)
    db_session.flush()

    return user


def create_temporary_course_roleMB(role_service):

    return role_service.create_roleMB(
        RoleCreateSchemaMB(
            name="Temporary Course Instructor",
            code="temporary_course_instructor_test",
            scope_type="course",
        )
    )


def test_assign_temporary_role_successfullyMB(db_session):

    role_service = RoleServiceMB(db_session)

    user = create_temporary_role_userMB(db_session)
    role = create_temporary_course_roleMB(role_service)

    expires_at = datetime.now(timezone.utc) + timedelta(hours=2)

    assignment = role_service.assign_temporary_roleMB(
        user_id=user.id,
        role_id=role.id,
        scope_type="course",
        scope_id=100,
        expires_at=expires_at,
    )

    assert assignment.id is not None
    assert assignment.user_id == user.id
    assert assignment.role_id == role.id
    assert assignment.scope_type == "course"
    assert assignment.scope_id == 100
    assert assignment.is_active is True
    assert assignment.expires_at is not None


def test_temporary_role_accepts_naive_datetimeMB(db_session):

    role_service = RoleServiceMB(db_session)

    user = create_temporary_role_userMB(db_session)
    role = create_temporary_course_roleMB(role_service)

    expires_at = datetime.now() + timedelta(hours=2)

    assignment = role_service.assign_temporary_roleMB(
        user_id=user.id,
        role_id=role.id,
        scope_type="course",
        scope_id=100,
        expires_at=expires_at,
    )

    assert assignment.is_active is True


def test_temporary_role_rejects_expired_datetimeMB(db_session):

    role_service = RoleServiceMB(db_session)

    user = create_temporary_role_userMB(db_session)
    role = create_temporary_course_roleMB(role_service)

    expires_at = datetime.now(timezone.utc) - timedelta(minutes=5)

    with pytest.raises(ValueError):

        role_service.assign_temporary_roleMB(
            user_id=user.id,
            role_id=role.id,
            scope_type="course",
            scope_id=100,
            expires_at=expires_at,
        )


def test_temporary_role_rejects_expiry_before_startMB(db_session):

    role_service = RoleServiceMB(db_session)

    user = create_temporary_role_userMB(db_session)
    role = create_temporary_course_roleMB(role_service)

    starts_at = datetime.now(timezone.utc) + timedelta(hours=2)
    expires_at = datetime.now(timezone.utc) + timedelta(hours=1)

    with pytest.raises(ValueError):

        role_service.assign_temporary_roleMB(
            user_id=user.id,
            role_id=role.id,
            scope_type="course",
            scope_id=100,
            starts_at=starts_at,
            expires_at=expires_at,
        )


def test_temporary_role_requires_expiry_dateMB(db_session):

    role_service = RoleServiceMB(db_session)

    user = create_temporary_role_userMB(db_session)
    role = create_temporary_course_roleMB(role_service)

    with pytest.raises(ValueError):

        role_service.assign_temporary_roleMB(
            user_id=user.id,
            role_id=role.id,
            scope_type="course",
            scope_id=100,
            expires_at=None,
        )


def test_revoked_temporary_role_can_be_assigned_againMB(db_session):

    role_service = RoleServiceMB(db_session)

    user = create_temporary_role_userMB(db_session)
    role = create_temporary_course_roleMB(role_service)

    first_assignment = role_service.assign_temporary_roleMB(
        user_id=user.id,
        role_id=role.id,
        scope_type="course",
        scope_id=100,
        expires_at=datetime.now(timezone.utc) + timedelta(hours=1),
    )

    role_service.revoke_user_roleMB(
        assignment_id=first_assignment.id,
        user_id=user.id,
    )

    second_assignment = role_service.assign_temporary_roleMB(
        user_id=user.id,
        role_id=role.id,
        scope_type="course",
        scope_id=100,
        expires_at=datetime.now(timezone.utc) + timedelta(hours=2),
    )

    assert second_assignment.id == first_assignment.id
    assert second_assignment.is_active is True