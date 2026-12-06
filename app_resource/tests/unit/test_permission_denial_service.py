from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from app_resource.services.permission_denial_service import (
    PermissionDenialServiceMB,
)


@pytest.fixture
def permission_denial_serviceMB():

    db = MagicMock()

    service = PermissionDenialServiceMB(db)

    return service, db


def test_create_permission_denial_successMB(
    permission_denial_serviceMB,
):

    service, db = permission_denial_serviceMB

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

    service.denial_repository.get_permission_denialMB.return_value = None

    service.denial_repository.create_permission_denialMB.return_value = (
        SimpleNamespace(
            id=100,
            user_id=1,
            permission_id=10,
            is_active=True,
        )
    )

    result = service.create_permission_denialMB(
        user_id=1,
        permission_id=10,
        scope_type="system",
        reason="Security investigation",
    )

    assert result.id == 100
    db.commit.assert_called_once()


def test_create_permission_denial_requires_reasonMB(
    permission_denial_serviceMB,
):

    service, db = permission_denial_serviceMB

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

        service.create_permission_denialMB(
            user_id=1,
            permission_id=10,
            scope_type="system",
            reason="   ",
        )


def test_create_course_denial_requires_scope_idMB(
    permission_denial_serviceMB,
):

    service, db = permission_denial_serviceMB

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

        service.create_permission_denialMB(
            user_id=1,
            permission_id=10,
            scope_type="course",
            scope_id=None,
            reason="Security restriction",
        )


def test_create_permission_denial_rejects_expired_dateMB(
    permission_denial_serviceMB,
):

    service, db = permission_denial_serviceMB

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

        service.create_permission_denialMB(
            user_id=1,
            permission_id=10,
            scope_type="system",
            reason="Expired denial",
            expires_at=expired_date,
        )


def test_check_permission_denial_uses_repositoryMB(
    permission_denial_serviceMB,
):

    service, _ = permission_denial_serviceMB

    service.denial_repository.check_permission_denialMB.return_value = True

    result = service.check_permission_denialMB(
        user_id=1,
        permission_id=10,
        scope_type="course",
        scope_id=5,
    )

    assert result is True

    service.denial_repository.check_permission_denialMB.assert_called_once()