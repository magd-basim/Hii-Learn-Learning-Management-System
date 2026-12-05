
import pytest

from app_resource.core.exceptions import (
    UserAlreadyExistsErrorMB,
    UserNotFoundErrorMB,
)
from app_resource.models.user import UserModelMB
from app_resource.schemas.user import (
    UserCreateSchemaMB,
    UserUpdateSchemaMB,
)
from app_resource.schemas.user_profile import (
    UserProfileUpdateSchemaMB,
)
from app_resource.services.user_service import UserServiceMB


@pytest.fixture
def user_service(db_session):

    return UserServiceMB(db_session)


@pytest.fixture
def existing_user(db_session):

    user = UserModelMB(
        username="userservice",
        email="userservice@example.com",
        hashed_password=None,
        first_name="Ahmed",
        last_name="Ali",
        is_active=True,
        is_verified=False,
    )

    db_session.add(user)
    db_session.flush()
    db_session.refresh(user)

    return user


def test_create_user_account_successfully(user_service):

    user_data = UserCreateSchemaMB(
        username="newstudent",
        email="newstudent@example.com",
        first_name="Mohammed",
        last_name="Ali",
    )

    user = user_service.create_user_accountMB(user_data)

    assert user.id is not None
    assert user.username == "newstudent"
    assert user.email == "newstudent@example.com"


def test_create_user_with_existing_email(
    user_service,
    existing_user,
):

    user_data = UserCreateSchemaMB(
        username="anotherstudent",
        email=existing_user.email,
        first_name="Mohammed",
        last_name="Ali",
    )

    with pytest.raises(UserAlreadyExistsErrorMB):

        user_service.create_user_accountMB(user_data)


def test_create_user_with_existing_username(
    user_service,
    existing_user,
):

    user_data = UserCreateSchemaMB(
        username=existing_user.username,
        email="another@example.com",
        first_name="Mohammed",
        last_name="Ali",
    )

    with pytest.raises(UserAlreadyExistsErrorMB):

        user_service.create_user_accountMB(user_data)


def test_get_user_details_successfully(
    user_service,
    existing_user,
):

    user = user_service.get_user_detailsMB(existing_user.id)

    assert user.id == existing_user.id
    assert user.email == existing_user.email


def test_get_nonexistent_user(user_service):

    with pytest.raises(UserNotFoundErrorMB):

        user_service.get_user_detailsMB(999999)


def test_update_user_details_successfully(
    user_service,
    existing_user,
):

    update_data = UserUpdateSchemaMB(
        first_name="Mohammed",
        last_name="Hassan",
    )

    updated_user = user_service.update_user_detailsMB(
        existing_user.id,
        update_data,
    )

    assert updated_user.first_name == "Mohammed"
    assert updated_user.last_name == "Hassan"


def test_update_user_with_existing_email(
    user_service,
    db_session,
    existing_user,
):

    second_user = UserModelMB(
        username="seconduser",
        email="seconduser@example.com",
        hashed_password=None,
        first_name="Ali",
        last_name="Ahmed",
    )

    db_session.add(second_user)
    db_session.flush()

    update_data = UserUpdateSchemaMB(
        email=existing_user.email,
    )

    with pytest.raises(UserAlreadyExistsErrorMB):

        user_service.update_user_detailsMB(
            second_user.id,
            update_data,
        )


def test_update_user_profile_successfully(
    user_service,
    existing_user,
):

    profile_data = UserProfileUpdateSchemaMB(
        phone_number="+967700000000",
        bio="Hii Learn student",
    )

    profile = user_service.update_user_profileMB(
        existing_user.id,
        profile_data,
    )

    assert profile.user_id == existing_user.id
    assert profile.phone_number == "+967700000000"
    assert profile.bio == "Hii Learn student"


def test_update_existing_user_profile(
    user_service,
    existing_user,
):

    first_profile = UserProfileUpdateSchemaMB(
        phone_number="+967700000000",
        bio="First bio",
    )

    user_service.update_user_profileMB(
        existing_user.id,
        first_profile,
    )

    second_profile = UserProfileUpdateSchemaMB(
        bio="Updated bio",
    )

    updated_profile = user_service.update_user_profileMB(
        existing_user.id,
        second_profile,
    )

    assert updated_profile.bio == "Updated bio"
    assert updated_profile.phone_number == "+967700000000"


def test_update_profile_for_nonexistent_user(user_service):

    profile_data = UserProfileUpdateSchemaMB(
        bio="Test bio",
    )

    with pytest.raises(UserNotFoundErrorMB):

        user_service.update_user_profileMB(
            999999,
            profile_data,
        )


def test_deactivate_user_account(
    user_service,
    existing_user,
):

    user = user_service.deactivate_user_accountMB(
        existing_user.id
    )

    assert user.is_active is False


def test_activate_user_account(
    user_service,
    existing_user,
):

    existing_user.is_active = False

    user = user_service.activate_user_accountMB(
        existing_user.id
    )

    assert user.is_active is True


def test_deactivate_nonexistent_user(user_service):

    with pytest.raises(UserNotFoundErrorMB):

        user_service.deactivate_user_accountMB(999999)


def test_activate_nonexistent_user(user_service):

    with pytest.raises(UserNotFoundErrorMB):

        user_service.activate_user_accountMB(999999)
