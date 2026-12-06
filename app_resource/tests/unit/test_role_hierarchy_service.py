from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from app_resource.services.role_hierarchy_service import (
    RoleHierarchyServiceMB,
)


@pytest.fixture
def role_hierarchy_serviceMB():

    db = MagicMock()

    service = RoleHierarchyServiceMB(db)

    return service, db


def test_validate_role_hierarchy_accepts_valid_system_rolesMB(
    role_hierarchy_serviceMB,
):

    service, db = role_hierarchy_serviceMB

    parent_role = SimpleNamespace(
        id=1,
        scope_type="system",
        is_active=True,
    )

    child_role = SimpleNamespace(
        id=2,
        scope_type="system",
        is_active=True,
    )

    db.get.side_effect = [
        parent_role,
        child_role,
    ]

    service.role_hierarchy_repository.get_child_role_idsMB.return_value = []

    result = service.validate_role_hierarchyMB(
        parent_role_id=1,
        child_role_id=2,
    )

    assert result is True


def test_validate_role_hierarchy_rejects_self_referenceMB(
    role_hierarchy_serviceMB,
):

    service, db = role_hierarchy_serviceMB

    result = service.validate_role_hierarchyMB(
        parent_role_id=1,
        child_role_id=1,
    )

    assert result is False
    db.get.assert_not_called()


def test_validate_role_hierarchy_rejects_circular_relationshipMB(
    role_hierarchy_serviceMB,
):

    service, db = role_hierarchy_serviceMB

    parent_role = SimpleNamespace(
        id=1,
        scope_type="system",
        is_active=True,
    )

    child_role = SimpleNamespace(
        id=2,
        scope_type="system",
        is_active=True,
    )

    db.get.side_effect = [
        parent_role,
        child_role,
    ]

    service.role_hierarchy_repository.get_child_role_idsMB.return_value = [
        1
    ]

    result = service.validate_role_hierarchyMB(
        parent_role_id=1,
        child_role_id=2,
    )

    assert result is False


def test_validate_role_hierarchy_rejects_course_rolesMB(
    role_hierarchy_serviceMB,
):

    service, db = role_hierarchy_serviceMB

    parent_role = SimpleNamespace(
        id=1,
        scope_type="course",
        is_active=True,
    )

    child_role = SimpleNamespace(
        id=2,
        scope_type="system",
        is_active=True,
    )

    db.get.side_effect = [
        parent_role,
        child_role,
    ]

    with pytest.raises(ValueError):
        service.validate_role_hierarchyMB(
            parent_role_id=1,
            child_role_id=2,
        )


def test_get_inherited_role_permissions_returns_unique_permissionsMB(
    role_hierarchy_serviceMB,
):

    service, db = role_hierarchy_serviceMB

    root_role = SimpleNamespace(
        id=1,
        is_active=True,
    )

    child_role = SimpleNamespace(
        id=2,
        is_active=True,
    )

    permission_one = SimpleNamespace(id=10, code="user.read")
    permission_two = SimpleNamespace(id=20, code="course.read")

    db.get.side_effect = [
        root_role,
        child_role,
    ]

    service.role_hierarchy_repository.get_child_role_idsMB.side_effect = [
        [2],
        [],
    ]

    service.permission_repository.get_role_permissionsMB.side_effect = [
        [permission_one, permission_two],
    ]

    result = service.get_inherited_role_permissionsMB(
        role_id=1,
    )

    assert len(result) == 2
    assert {item.id for item in result} == {10, 20}


def test_check_role_inheritance_finds_descendantMB(
    role_hierarchy_serviceMB,
):

    service, _ = role_hierarchy_serviceMB

    service.role_hierarchy_repository.get_child_role_idsMB.side_effect = [
        [2],
        [3],
        [],
    ]

    result = service.check_role_inheritanceMB(
        parent_role_id=1,
        child_role_id=3,
    )

    assert result is True