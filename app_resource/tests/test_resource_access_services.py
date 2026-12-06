
from types import SimpleNamespace

from app_resource.services.course_access_service import (
    CourseAccessServiceMB,
)
from app_resource.services.resource_access_service import (
    ResourceAccessServiceMB,
)


class FakeRoleServiceMB:

    def __init__(self, assignments):
        self.assignments = assignments
        self.last_scope_id = None

    def get_user_rolesMB(
        self,
        user_id,
        scope_type=None,
        scope_id=None,
        active_only=True,
    ):
        self.last_scope_id = scope_id

        return [
            assignment
            for assignment in self.assignments
            if assignment.scope_type == scope_type
            and (
                scope_type != "course"
                or assignment.scope_id == scope_id
            )
        ]


class FakeAuthorizationServiceMB:

    def __init__(self, allowed_permissions=None):
        self.allowed_permissions = allowed_permissions or set()
        self.last_scope_id = None
        self.last_permission_code = None

    def has_permissionMB(
        self,
        user_id,
        permission_code,
        scope_type="system",
        scope_id=None,
    ):
        self.last_scope_id = scope_id
        self.last_permission_code = permission_code

        return (
            user_id,
            permission_code,
            scope_type,
            scope_id,
        ) in self.allowed_permissions


class FakeOwnershipServiceMB:

    def is_resource_ownerMB(
        self,
        current_user_id,
        resource_owner_id,
    ):
        return current_user_id == resource_owner_id


def create_course_access_serviceMB(assignments=None, permissions=None):
    service = CourseAccessServiceMB.__new__(
        CourseAccessServiceMB
    )

    service.role_service = FakeRoleServiceMB(
        assignments or []
    )

    service.authorization_service = FakeAuthorizationServiceMB(
        permissions
    )

    return service


def create_resource_access_serviceMB(
    assignments=None,
    permissions=None,
):
    service = ResourceAccessServiceMB.__new__(
        ResourceAccessServiceMB
    )

    service.ownership_service = FakeOwnershipServiceMB()

    service.course_access_service = (
        create_course_access_serviceMB(
            assignments=assignments,
            permissions=permissions,
        )
    )

    service.authorization_service = FakeAuthorizationServiceMB(
        permissions
    )

    return service


def create_assignmentMB(
    role_code,
    course_id,
    scope_type="course",
):
    return SimpleNamespace(
        scope_type=scope_type,
        scope_id=course_id,
        role=SimpleNamespace(
            code=role_code,
        ),
    )


def test_user_membership_is_limited_to_assigned_course():
    service = create_course_access_serviceMB(
        assignments=[
            create_assignmentMB("student", 10),
        ]
    )

    assert service.check_user_course_membershipMB(
        user_id=5,
        course_id=10,
    ) is True

    assert service.check_user_course_membershipMB(
        user_id=5,
        course_id=20,
    ) is False


def test_course_role_is_limited_to_its_scope():
    service = create_course_access_serviceMB(
        assignments=[
            create_assignmentMB("instructor", 10),
        ]
    )

    assert service.check_user_course_roleMB(
        user_id=5,
        course_id=10,
        role_code="instructor",
    ) is True

    assert service.check_user_course_roleMB(
        user_id=5,
        course_id=20,
        role_code="instructor",
    ) is False


def test_student_cannot_be_validated_as_instructor():
    service = create_course_access_serviceMB(
        assignments=[
            create_assignmentMB("student", 10),
        ]
    )

    assert service.validate_course_instructorMB(
        user_id=5,
        course_id=10,
    ) is False


def test_instructor_can_be_validated_in_own_course():
    service = create_course_access_serviceMB(
        assignments=[
            create_assignmentMB("instructor", 10),
        ]
    )

    assert service.validate_course_instructorMB(
        user_id=5,
        course_id=10,
    ) is True


def test_course_membership_does_not_replace_permission_check():
    service = create_course_access_serviceMB(
        assignments=[
            create_assignmentMB("student", 10),
        ]
    )

    assert service.check_user_course_accessMB(
        user_id=5,
        course_id=10,
        permission_code="course.delete",
    ) is False


def test_course_permission_uses_requested_course_scope():
    service = create_course_access_serviceMB(
        permissions={
            (5, "course.read", "course", 10),
        }
    )

    assert service.check_user_course_permissionMB(
        user_id=5,
        course_id=10,
        permission_code="course.read",
    ) is True

    assert service.check_user_course_permissionMB(
        user_id=5,
        course_id=20,
        permission_code="course.read",
    ) is False


def test_resource_owner_can_access_own_resource():
    service = create_resource_access_serviceMB()

    resource = SimpleNamespace(
        owner_id=5,
        course_id=10,
    )

    assert service.check_user_resource_accessMB(
        current_user_id=5,
        resource=resource,
    ) is True


def test_non_owner_without_permission_is_denied():
    service = create_resource_access_serviceMB()

    resource = SimpleNamespace(
        owner_id=8,
        course_id=10,
    )

    assert service.check_user_resource_accessMB(
        current_user_id=5,
        resource=resource,
    ) is False


def test_non_owner_with_course_permission_is_allowed():
    service = create_resource_access_serviceMB(
        permissions={
            (5, "resource.read", "course", 10),
        }
    )

    resource = SimpleNamespace(
        owner_id=8,
        course_id=10,
    )

    assert service.check_user_resource_accessMB(
        current_user_id=5,
        resource=resource,
    ) is True


def test_resource_permission_uses_resource_course_id():
    service = create_resource_access_serviceMB(
        permissions={
            (5, "resource.update", "course", 10),
        }
    )

    resource = SimpleNamespace(
        owner_id=8,
        course_id=10,
    )

    assert service.check_user_resource_update_accessMB(
        current_user_id=5,
        resource=resource,
    ) is True


def test_resource_permission_does_not_leak_to_another_course():
    service = create_resource_access_serviceMB(
        permissions={
            (5, "resource.delete", "course", 10),
        }
    )

    resource = SimpleNamespace(
        owner_id=8,
        course_id=20,
    )

    assert service.check_user_resource_delete_accessMB(
        current_user_id=5,
        resource=resource,
    ) is False


def test_resource_owner_can_update_own_resource():
    service = create_resource_access_serviceMB()

    resource = SimpleNamespace(
        owner_id=5,
        course_id=10,
    )

    assert service.check_user_resource_update_accessMB(
        current_user_id=5,
        resource=resource,
    ) is True


def test_resource_owner_can_delete_own_resource():
    service = create_resource_access_serviceMB()

    resource = SimpleNamespace(
        owner_id=5,
        course_id=10,
    )

    assert service.check_user_resource_delete_accessMB(
        current_user_id=5,
        resource=resource,
    ) is True


def test_resource_course_access_uses_its_course_id():
    service = create_resource_access_serviceMB(
        permissions={
            (5, "course.read", "course", 10),
        }
    )

    resource = SimpleNamespace(
        course_id=10,
    )

    assert service.validate_resource_course_accessMB(
        current_user_id=5,
        resource=resource,
    ) is True


def test_resource_without_course_id_is_rejected():
    service = create_resource_access_serviceMB()

    resource = SimpleNamespace(
        owner_id=5,
    )

    assert service.validate_resource_course_accessMB(
        current_user_id=5,
        resource=resource,
    ) is False
