from types import SimpleNamespace
from unittest.mock import MagicMock

from app_resource.services.resource_access_service import (
    ResourceAccessServiceMB,
)


def create_resource_access_serviceMB():

    service = ResourceAccessServiceMB(
        db=MagicMock(),
    )

    service.authorization_service = MagicMock()

    return service


def test_resource_owner_relationship_is_detectedMB():

    service = create_resource_access_serviceMB()

    resource = SimpleNamespace(
        user_id=10,
        course_id=100,
    )

    result = service.check_user_resource_relationshipMB(
        current_user_id=10,
        resource=resource,
    )

    assert result == "owner"


def test_unrelated_user_has_no_resource_relationshipMB():

    service = create_resource_access_serviceMB()

    service.authorization_service.check_user_scope_accessMB.return_value = (
        False
    )

    resource = SimpleNamespace(
        user_id=10,
        course_id=100,
    )

    result = service.check_user_resource_relationshipMB(
        current_user_id=20,
        resource=resource,
    )

    assert result == "unrelated"


def test_course_member_relationship_is_detectedMB():

    service = create_resource_access_serviceMB()

    service.authorization_service.check_user_scope_accessMB.return_value = (
        True
    )

    resource = SimpleNamespace(
        user_id=10,
        course_id=100,
    )

    result = service.check_user_resource_relationshipMB(
        current_user_id=20,
        resource=resource,
    )

    assert result == "course_member"


def test_course_role_relationship_is_detectedMB():

    service = create_resource_access_serviceMB()

    service.authorization_service.check_user_scope_accessMB.return_value = (
        True
    )

    service.authorization_service.check_user_roleMB.return_value = True

    resource = SimpleNamespace(
        user_id=10,
        course_id=100,
    )

    result = service.check_user_resource_relationshipMB(
        current_user_id=20,
        resource=resource,
        course_role_code="instructor",
    )

    assert result == "course_role"


def test_owner_read_requires_permission_checkMB():

    service = create_resource_access_serviceMB()

    service.authorization_service.check_user_permissionMB.return_value = True

    resource = SimpleNamespace(
        user_id=10,
        course_id=100,
    )

    result = service.check_user_resource_accessMB(
        current_user_id=10,
        resource=resource,
        permission_code="resource.read",
        action="read",
    )

    assert result is True

    service.authorization_service.check_user_permissionMB.assert_called_once_with(
        user_id=10,
        permission_code="resource.read",
        scope_type="course",
        scope_id=100,
    )


def test_owner_read_is_rejected_when_permission_is_deniedMB():

    service = create_resource_access_serviceMB()

    service.authorization_service.check_user_permissionMB.return_value = False

    resource = SimpleNamespace(
        user_id=10,
        course_id=100,
    )

    result = service.check_user_resource_accessMB(
        current_user_id=10,
        resource=resource,
        permission_code="resource.read",
        action="read",
    )

    assert result is False

    service.authorization_service.check_user_permissionMB.assert_called_once()


def test_course_member_requires_read_permissionMB():

    service = create_resource_access_serviceMB()

    service.authorization_service.check_user_scope_accessMB.return_value = (
        True
    )

    service.authorization_service.check_user_permissionMB.return_value = (
        False
    )

    resource = SimpleNamespace(
        user_id=10,
        course_id=100,
    )

    result = service.check_user_resource_accessMB(
        current_user_id=20,
        resource=resource,
        permission_code="resource.read",
        action="read",
    )

    assert result is False


def test_course_member_with_read_permission_can_read_resourceMB():

    service = create_resource_access_serviceMB()

    service.authorization_service.check_user_scope_accessMB.return_value = (
        True
    )

    service.authorization_service.check_user_permissionMB.return_value = (
        True
    )

    resource = SimpleNamespace(
        user_id=10,
        course_id=100,
    )

    result = service.check_user_resource_accessMB(
        current_user_id=20,
        resource=resource,
        permission_code="resource.read",
        action="read",
    )

    assert result is True


def test_resource_update_requires_explicit_permissionMB():

    service = create_resource_access_serviceMB()

    service.authorization_service.check_user_scope_accessMB.return_value = (
        True
    )

    service.authorization_service.check_user_permissionMB.return_value = (
        False
    )

    resource = SimpleNamespace(
        user_id=10,
        course_id=100,
    )

    result = service.check_user_resource_update_accessMB(
        current_user_id=20,
        resource=resource,
        permission_code="resource.update",
    )

    assert result is False

    service.authorization_service.check_user_permissionMB.assert_called_once()


def test_resource_delete_requires_explicit_permissionMB():

    service = create_resource_access_serviceMB()

    service.authorization_service.check_user_scope_accessMB.return_value = (
        True
    )

    service.authorization_service.check_user_permissionMB.return_value = (
        True
    )

    resource = SimpleNamespace(
        user_id=10,
        course_id=100,
    )

    result = service.check_user_resource_delete_accessMB(
        current_user_id=20,
        resource=resource,
        permission_code="resource.delete",
    )

    assert result is True


def test_owner_must_have_update_permission_to_update_resourceMB():

    service = create_resource_access_serviceMB()

    service.authorization_service.check_user_permissionMB.return_value = (
        False
    )

    resource = SimpleNamespace(
        user_id=10,
        course_id=100,
    )

    result = service.check_user_resource_update_accessMB(
        current_user_id=10,
        resource=resource,
        permission_code="resource.update",
    )

    assert result is False


def test_owner_must_have_delete_permission_to_delete_resourceMB():

    service = create_resource_access_serviceMB()

    service.authorization_service.check_user_permissionMB.return_value = (
        False
    )

    resource = SimpleNamespace(
        user_id=10,
        course_id=100,
    )

    result = service.check_user_resource_delete_accessMB(
        current_user_id=10,
        resource=resource,
        permission_code="resource.delete",
    )

    assert result is False


def test_resource_without_course_id_cannot_be_updated_by_non_ownerMB():

    service = create_resource_access_serviceMB()

    resource = SimpleNamespace(
        user_id=10,
    )

    result = service.check_user_resource_update_accessMB(
        current_user_id=20,
        resource=resource,
        permission_code="resource.update",
    )

    assert result is False


def test_missing_resource_is_rejectedMB():

    service = create_resource_access_serviceMB()

    result = service.check_user_resource_accessMB(
        current_user_id=10,
        resource=None,
        permission_code="resource.read",
    )

    assert result is False


def test_resource_course_access_uses_resource_course_idMB():

    service = create_resource_access_serviceMB()

    service.authorization_service.check_user_permissionMB.return_value = (
        True
    )

    resource = SimpleNamespace(
        course_id=100,
    )

    result = service.validate_resource_course_accessMB(
        current_user_id=10,
        resource=resource,
        permission_code="course.read",
    )

    assert result is True

    service.authorization_service.check_user_permissionMB.assert_called_once_with(
        user_id=10,
        permission_code="course.read",
        scope_type="course",
        scope_id=100,
    )


def test_resource_without_course_id_is_rejectedMB():

    service = create_resource_access_serviceMB()

    resource = SimpleNamespace(
        user_id=10,
    )

    result = service.validate_resource_course_accessMB(
        current_user_id=10,
        resource=resource,
        permission_code="course.read",
    )

    assert result is False