from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from app_resource.core.exceptions import UserAlreadyExistsErrorMB
from app_resource.services.user_permission_service import (
    UserPermissionServiceMB,
)


@pytest.fixture
def user_permission_serviceMB():

    db = MagicMock()

    service = UserPermissionServiceMB(db)

    return service, db


def test_grant_permission_to_user_successMB(
    user_permission_serviceMB,
):

    service, db = user_permission_serviceMB

    user = SimpleNamespace(
        id=1,
        is_active=True,
    )

    permission = SimpleNamespace(
        id=10,
        is_active=True,
    )

    created_permission = SimpleNamespace(
        id=100,
        user_id=1,
        permission_id=10,
    )

    db.get.return_value = user

    service.permission_repository.get_permission_by_idMB.return_value = (
        permission
    )

    service.user_permission_repository.get_user_permissionMB.return_value = (
        None
    )

    service.user_permission_repository.create_user_permissionMB.return_value = (
        created_permission
    )

    result = service.grant_permission_to_userMB(
        user_id=1,
        permission_id=10,
        scope_type="system",
    )

    assert result.id == 100
    db.commit.assert_called_once()


def test_grant_permission_rejects_duplicate_active_permissionMB(
    user_permission_serviceMB,
):

    service, db = user_permission_serviceMB

    db.get.return_value = SimpleNamespace(
        id=1,
        is_active=True,
    )

    service.permission_repository.get_permission_by_idMB.return_value = (
        SimpleNamespace(
            id=10,
            is_active=True,
        )
    )

    service.user_permission_repository.get_user_permissionMB.return_value = (
        SimpleNamespace(is_active=True)
    )

    with pytest.raises(UserAlreadyExistsErrorMB):

        service.grant_permission_to_userMB(
            user_id=1,
            permission_id=10,
            scope_type="system",
        )


def test_grant_course_permission_requires_course_idMB(
    user_permission_serviceMB,
):

    service, db = user_permission_serviceMB

    db.get.return_value = SimpleNamespace(
        id=1,
        is_active=True,
    )

    service.permission_repository.get_permission_by_idMB.return_value = (
        SimpleNamespace(
            id=10,
            is_active=True,
        )
    )

    with pytest.raises(ValueError):

        service.grant_permission_to_userMB(
            user_id=1,
            permission_id=10,
            scope_type="course",
            scope_id=None,
        )


def test_grant_temporary_permission_rejects_expired_dateMB(
    user_permission_serviceMB,
):

    service, db = user_permission_serviceMB

    db.get.return_value = SimpleNamespace(
        id=1,
        is_active=True,
    )

    service.permission_repository.get_permission_by_idMB.return_value = (
        SimpleNamespace(
            id=10,
            is_active=True,
        )
    )

    expired_date = datetime.now(timezone.utc) - timedelta(minutes=1)

    with pytest.raises(ValueError):

        service.grant_permission_to_userMB(
            user_id=1,
            permission_id=10,
            scope_type="system",
            expires_at=expired_date,
        )


def test_revoke_direct_permission_deactivates_recordMB(
    user_permission_serviceMB,
):

    service, db = user_permission_serviceMB

    permission_record = SimpleNamespace(
        id=100,
        is_active=True,
    )

    service.user_permission_repository.get_user_permissionMB.return_value = (
        permission_record
    )

    result = service.revoke_user_permissionMB(
        user_id=1,
        permission_id=10,
        scope_type="system",
    )

    assert result is True

    service.user_permission_repository.remove_user_permissionMB.assert_called_once_with(
        permission_record
    )

    db.commit.assert_called_once()