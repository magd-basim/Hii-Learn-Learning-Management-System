from app_resource.models.user import UserModelMB
from app_resource.schemas.role import (
    RoleCreateSchemaMB,
    RoleUpdateSchemaMB,
    UserRoleAssignmentCreateSchemaMB,
)
from app_resource.services.role_service import RoleServiceMB
from app_resource.utils.authorization_seed import (
    seed_authorization_dataMB,
)


def create_role_management_userMB(db_session):

    user = UserModelMB(
        username="role_management_user",
        email="role_management_user@example.com",
        hashed_password="test-password-hash",
        first_name="Role",
        last_name="Management",
        is_active=True,
        is_verified=True,
    )

    db_session.add(user)
    db_session.flush()
    db_session.refresh(user)

    return user


def test_seed_default_roles_is_idempotentMB(db_session):

    first_result = seed_authorization_dataMB(db_session)
    second_result = seed_authorization_dataMB(db_session)

    assert set(first_result["created"]) == {
        "super_admin",
        "admin",
        "instructor",
        "assistant_instructor",
        "student",
    }

    assert second_result["created"] == []

    assert set(second_result["existing"]) == {
        "super_admin",
        "admin",
        "instructor",
        "assistant_instructor",
        "student",
    }


def test_default_roles_have_expected_scopesMB(db_session):

    seed_authorization_dataMB(db_session)

    role_service = RoleServiceMB(db_session)

    system_roles = role_service.get_rolesMB(
        scope_type="system",
        active_only=True,
    )

    course_roles = role_service.get_rolesMB(
        scope_type="course",
        active_only=True,
    )

    assert {
        role.code for role in system_roles
        if role.is_system
    } == {
        "super_admin",
        "admin",
    }

    assert {
        role.code for role in course_roles
        if role.is_system
    } == {
        "instructor",
        "assistant_instructor",
        "student",
    }


def test_same_user_can_have_same_role_in_different_coursesMB(
    db_session,
):

    user = create_role_management_userMB(db_session)

    role_service = RoleServiceMB(db_session)

    role = role_service.create_roleMB(
        RoleCreateSchemaMB(
            name="Course Student",
            code="course_student_multi_test",
            scope_type="course",
        )
    )

    first_assignment = role_service.assign_role_to_userMB(
        UserRoleAssignmentCreateSchemaMB(
            user_id=user.id,
            role_id=role.id,
            scope_type="course",
            scope_id=10,
        )
    )

    second_assignment = role_service.assign_role_to_userMB(
        UserRoleAssignmentCreateSchemaMB(
            user_id=user.id,
            role_id=role.id,
            scope_type="course",
            scope_id=20,
        )
    )

    assert first_assignment.id != second_assignment.id
    assert first_assignment.scope_key == "course:10"
    assert second_assignment.scope_key == "course:20"


def test_revoked_role_is_not_returned_as_activeMB(db_session):

    user = create_role_management_userMB(db_session)

    role_service = RoleServiceMB(db_session)

    role = role_service.create_roleMB(
        RoleCreateSchemaMB(
            name="Revocable Instructor",
            code="revocable_instructor_test",
            scope_type="course",
        )
    )

    assignment = role_service.assign_role_to_userMB(
        UserRoleAssignmentCreateSchemaMB(
            user_id=user.id,
            role_id=role.id,
            scope_type="course",
            scope_id=10,
        )
    )

    role_service.revoke_user_roleMB(
        assignment_id=assignment.id,
        user_id=user.id,
    )

    active_assignments = role_service.get_user_rolesMB(
        user_id=user.id,
        scope_type="course",
        scope_id=10,
        active_only=True,
    )

    assert all(
        item.id != assignment.id
        for item in active_assignments
    )


def test_inactive_role_is_not_returned_as_active_assignmentMB(
    db_session,
):

    user = create_role_management_userMB(db_session)

    role_service = RoleServiceMB(db_session)

    role = role_service.create_roleMB(
        RoleCreateSchemaMB(
            name="Inactive Course Role",
            code="inactive_course_role_test",
            scope_type="course",
        )
    )

    assignment = role_service.assign_role_to_userMB(
        UserRoleAssignmentCreateSchemaMB(
            user_id=user.id,
            role_id=role.id,
            scope_type="course",
            scope_id=10,
        )
    )

    role_service.update_roleMB(
        role.id,
        RoleUpdateSchemaMB(
            is_active=False,
        ),
    )

    active_assignments = role_service.get_user_rolesMB(
        user_id=user.id,
        scope_type="course",
        scope_id=10,
        active_only=True,
    )

    assert all(
        item.id != assignment.id
        for item in active_assignments
    )