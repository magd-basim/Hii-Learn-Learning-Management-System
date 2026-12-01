
import pytest

from app_resource.services.auth_service import AuthServiceMB
from app_resource.schemas.auth import UserRegisterSchemaMB
from app_resource.core.exceptions import UserAlreadyExistsErrorMB


def test_register_user_service(db_session):

    service = AuthServiceMB(db_session)

    user_data = UserRegisterSchemaMB(
        username="student01",
        email="student01@example.com",
        password="StrongPassword123!",
        first_name="Ahmed",
        last_name="Ali"
    )

    user = service.register_userMB(user_data)

    assert user.id is not None
    assert user.email == user_data.email
    assert user.hashed_password != user_data.password


def test_register_duplicate_user_service(db_session):

    service = AuthServiceMB(db_session)

    user_data = UserRegisterSchemaMB(
        username="student01",
        email="student01@example.com",
        password="StrongPassword123!",
        first_name="Ahmed",
        last_name="Ali"
    )

    service.register_userMB(user_data)

    with pytest.raises(UserAlreadyExistsErrorMB):
        service.register_userMB(user_data)
