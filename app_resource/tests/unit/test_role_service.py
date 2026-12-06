from datetime import datetime, timedelta, timezone

import pytest

from app_resource.core.exceptions import (
    UserAlreadyExistsErrorMB,
)
from app_resource.models.user import UserModelMB
from app_resource.schemas.role import (
    RoleCreateSchemaMB,
    UserRoleAssignmentCreateSchemaMB,
)
from app_resource.services.role_service import RoleServiceMB


@pytest.fixture
def role_service(db_session):

    return RoleServiceMB(db_session)


@pytest.fixture
def role_test_user(db_session):

    user = UserModelMB(
        username="role_test_user",
        email="role_test_user@example.com",
        hashed_password="test-password-hash",
        first_name="Role",
        last_name="Tester",
        is_active=True,
        is_verified=True,
    )

    db_session.add(user)
    db_session.flush()
    db_session.refresh(user)

    return user


def create_course_roleMB(role_service):

    return role_service.create_roleMB(
        RoleCreateSchemaMB(
            name="Course Instructor",
            code="course_instructor_test",
            description="Test course instructor role",
            scope_type="course",
        )
    )


def test_create_role_successfullyMB(role_service):

    role = role_service.create_roleMB(
        RoleCreateSchemaMB(
            name="Content Manager",
            code="content_manager_test",
            description="Manage course content",
            scope_type="course",
        )
    )

    assert role.id is not None
    assert role.code == "content_manager_test"
    assert role.scope_type == "course"
    assert role.is_active is True
    assert role.is_system is False


def test_create_duplicate_role_codeMB(role_service):

    role_service.create_roleMB(
        RoleCreateSchemaMB(
            name="First Role",
            code="duplicate_role_test",
            scope_type="system",
        )
    )

    with pytest.raises(UserAlreadyExistsErrorMB):

        role_service.create_roleMB(
            RoleCreateSchemaMB(
                name="Second Role",
                code="duplicate_role_test",
                scope_type="system",
            )
        )


def test_assign_course_role_to_userMB(
    role_service,
    role_test_user,
):

    role = create_course_roleMB(role_service)

    assignment = role_service.assign_role_to_userMB(
        UserRoleAssignmentCreateSchemaMB(
            user_id=role_test_user.id,
            role_id=role.id,
            scope_type="course",
            scope_id=25,
        )
    )

    assert assignment.id is not None
    assert assignment.user_id == role_test_user.id
    assert assignment.role_id == role.id
    assert assignment.scope_type == "course"
    assert assignment.scope_id == 25
    assert assignment.scope_key == "course:25"
    assert assignment.is_active is True


def test_system_role_assignment_does_not_accept_scope_id(
    role_service,
    role_test_user,
):

    role = role_service.create_roleMB(
        RoleCreateSchemaMB(
            name="System Auditor",
            code="system_auditor_test",
            scope_type="system",
        )
    )

    with pytest.raises(ValueError):

        role_service.assign_role_to_userMB(
            UserRoleAssignmentCreateSchemaMB(
                user_id=role_test_user.id,
                role_id=role.id,
                scope_type="system",
                scope_id=10,
            )
        )


def test_course_role_assignment_requires_course_id(
    role_service,
    role_test_user,
):

    role = create_course_roleMB(role_service)

    with pytest.raises(ValueError):

        role_service.assign_role_to_userMB(
            UserRoleAssignmentCreateSchemaMB(
                user_id=role_test_user.id,
                role_id=role.id,
                scope_type="course",
            )
        )


def test_role_assignment_rejects_scope_mismatch(
    role_service,
    role_test_user,
):

    role = create_course_roleMB(role_service)

    with pytest.raises(ValueError):

        role_service.assign_role_to_userMB(
            UserRoleAssignmentCreateSchemaMB(
                user_id=role_test_user.id,
                role_id=role.id,
                scope_type="system",
            )
        )


def test_role_assignment_rejects_expiry_before_start(
    role_service,
    role_test_user,
):

    role = create_course_roleMB(role_service)

    now = datetime.now(timezone.utc)

    with pytest.raises(ValueError):

        role_service.assign_role_to_userMB(
            UserRoleAssignmentCreateSchemaMB(
                user_id=role_test_user.id,
                role_id=role.id,
                scope_type="course",
                scope_id=25,
                starts_at=now,
                expires_at=now - timedelta(minutes=1),
            )
        )


def test_duplicate_user_role_assignment_is_rejected(
    role_service,
    role_test_user,
):

    role = create_course_roleMB(role_service)

    assignment_data = UserRoleAssignmentCreateSchemaMB(
        user_id=role_test_user.id,
        role_id=role.id,
        scope_type="course",
        scope_id=25,
    )

    role_service.assign_role_to_userMB(assignment_data)

    with pytest.raises(UserAlreadyExistsErrorMB):

        role_service.assign_role_to_userMB(assignment_data)


def test_course_role_query_includes_system_and_matching_course_roles(
    role_service,
    role_test_user,
):

    system_role = role_service.create_roleMB(
        RoleCreateSchemaMB(
            name="System Moderator",
            code="system_moderator_test",
            scope_type="system",
        )
    )

    course_role = create_course_roleMB(role_service)

    other_course_role = role_service.create_roleMB(
        RoleCreateSchemaMB(
            name="Other Course Instructor",
            code="other_course_instructor_test",
            scope_type="course",
        )
    )

    role_service.assign_role_to_userMB(
        UserRoleAssignmentCreateSchemaMB(
            user_id=role_test_user.id,
            role_id=system_role.id,
            scope_type="system",
        )
    )

    role_service.assign_role_to_userMB(
        UserRoleAssignmentCreateSchemaMB(
            user_id=role_test_user.id,
            role_id=course_role.id,
            scope_type="course",
            scope_id=25,
        )
    )

    role_service.assign_role_to_userMB(
        UserRoleAssignmentCreateSchemaMB(
            user_id=role_test_user.id,
            role_id=other_course_role.id,
            scope_type="course",
            scope_id=30,
        )
    )

    assignments = role_service.get_user_rolesMB(
        user_id=role_test_user.id,
        scope_type="course",
        scope_id=25,
    )

    returned_role_ids = {
        assignment.role_id
        for assignment in assignments
    }

    assert system_role.id in returned_role_ids
    assert course_role.id in returned_role_ids
    assert other_course_role.id not in returned_role_ids


def test_revoke_user_role_assignmentMB(
    role_service,
    role_test_user,
):

    role = create_course_roleMB(role_service)

    assignment = role_service.assign_role_to_userMB(
        UserRoleAssignmentCreateSchemaMB(
            user_id=role_test_user.id,
            role_id=role.id,
            scope_type="course",
            scope_id=25,
        )
    )

    revoked_assignment = role_service.revoke_user_roleMB(
        assignment_id=assignment.id,
        user_id=role_test_user.id,
    )

    assert revoked_assignment.is_active is False