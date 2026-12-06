from types import SimpleNamespace
from unittest.mock import MagicMock

from app_resource.services.resource_access_service import (
    ResourceAccessServiceMB,
)


def create_resource_access_serviceMB():

    service = ResourceAccessServiceMB(MagicMock())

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
        permission_code="course.update",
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
        permission_code="course.delete",
    )

    assert result is True