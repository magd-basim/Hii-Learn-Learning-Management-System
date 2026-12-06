
from app_resource.services.ownership_service import (
    OwnershipServiceMB,
)


def test_user_is_owner_of_own_resourceMB():

    ownership_service = OwnershipServiceMB()

    result = ownership_service.is_resource_ownerMB(
        current_user_id=10,
        resource_owner_id=10,
    )

    assert result is True


def test_user_is_not_owner_of_another_resourceMB():

    ownership_service = OwnershipServiceMB()

    result = ownership_service.is_resource_ownerMB(
        current_user_id=10,
        resource_owner_id=20,
    )

    assert result is False


def test_ensure_resource_owner_allows_ownerMB():

    ownership_service = OwnershipServiceMB()

    result = ownership_service.ensure_resource_ownerMB(
        current_user_id=15,
        resource_owner_id=15,
    )

    assert result is True


def test_ensure_resource_owner_rejects_another_userMB():

    ownership_service = OwnershipServiceMB()

    result = ownership_service.ensure_resource_ownerMB(
        current_user_id=15,
        resource_owner_id=25,
    )

    assert result is False
