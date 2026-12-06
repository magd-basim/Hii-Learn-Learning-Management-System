from app_resource.services.attribute_access_service import (
    AttributeAccessServiceMB,
)


def test_resource_access_rejects_missing_resourceMB():

    service = AttributeAccessServiceMB()

    result = service.evaluate_resource_access_conditionsMB(
        resource=None,
    )

    assert result is False