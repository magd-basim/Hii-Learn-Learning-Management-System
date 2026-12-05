from datetime import datetime, timedelta, timezone
from app_resource.core.exceptions import UserNotFoundErrorMB
import pytest
from app_resource.core.exceptions import InvalidCredentialsErrorMB
from app_resource.core.exceptions import (
    UserAlreadyExistsErrorMB,
    InvalidCredentialsErrorMB,
    InactiveUserErrorMB,
    LockedUserAccountErrorMB,
    InvalidTokenErrorMB,
)
from app_resource.core.security import (
    hash_passwordMB,
    create_access_tokenMB,
)
from app_resource.models.user import UserModelMB
from app_resource.schemas.auth import UserRegisterSchemaMB
from app_resource.services.auth_service import AuthServiceMB


@pytest.fixture
def auth_service(db_session):

    return AuthServiceMB(db_session)


@pytest.fixture
def auth_user(db_session):

    user = UserModelMB(
        username="authstudent",
        email="authstudent@example.com",
        hashed_password=hash_passwordMB("StrongPassword123!"),
        first_name="Ahmed",
        last_name="Ali",
        is_active=True,
        is_verified=True,
        is_locked=False,
        failed_login_attempts=0,
    )

    db_session.add(user)
    db_session.flush()
    db_session.refresh(user)

    return user


def test_register_user_service(db_session, disable_real_email_delivery):

    service = AuthServiceMB(db_session)

    user_data = UserRegisterSchemaMB(
        username="student01",
        email="student01@example.com",
        password="StrongPassword123!",
        first_name="Ahmed",
        last_name="Ali",
    )

    user = service.register_userMB(user_data)
    user.is_verified = True
    db_session.flush()

    assert user.id is not None
    assert user.email == user_data.email
    assert user.hashed_password != user_data.password


def test_register_duplicate_user_service(db_session, disable_real_email_delivery):

    service = AuthServiceMB(db_session)

    user_data = UserRegisterSchemaMB(
        username="student01",
        email="student01@example.com",
        password="StrongPassword123!",
        first_name="Ahmed",
        last_name="Ali",
    )

    service.register_userMB(user_data)

    with pytest.raises(UserAlreadyExistsErrorMB):

        service.register_userMB(user_data)


def test_authenticate_user_successfully(
    auth_service,
    auth_user,
):

    user = auth_service.authenticate_userMB(
        email=auth_user.email,
        password="StrongPassword123!",
    )

    assert user.id == auth_user.id
    assert user.failed_login_attempts == 0
    assert user.is_locked is False


def test_authenticate_user_with_wrong_password(
    auth_service,
    auth_user,
):

    with pytest.raises(InvalidCredentialsErrorMB):

        auth_service.authenticate_userMB(
            email=auth_user.email,
            password="WrongPassword123!",
        )

    assert auth_user.failed_login_attempts == 1


def test_authenticate_unverified_user(db_session):

    service = AuthServiceMB(db_session)

    user_data = UserRegisterSchemaMB(
        username="unverified_student",
        email="unverified@example.com",
        password="StrongPassword123!",
        first_name="Ahmed",
        last_name="Ali"
    )

    user = service.register_userMB(user_data)

    assert user.is_verified is False

    with pytest.raises(InvalidCredentialsErrorMB) as exc_info:
        service.authenticate_userMB(
            email=user.email,
            password="StrongPassword123!"
        )

    assert str(exc_info.value) == "Email verification is required"
    assert user.failed_login_attempts == 0

def test_authenticate_nonexistent_user(auth_service):

    with pytest.raises(InvalidCredentialsErrorMB):

        auth_service.authenticate_userMB(
            email="unknown@example.com",
            password="StrongPassword123!",
        )


def test_authenticate_inactive_user(
    auth_service,
    auth_user,
):

    auth_user.is_active = False

    with pytest.raises(InactiveUserErrorMB):

        auth_service.authenticate_userMB(
            email=auth_user.email,
            password="StrongPassword123!",
        )

def test_authenticate_unverified_user(
    db_session,
    disable_real_email_delivery
):
    service = AuthServiceMB(db_session)

    user_data = UserRegisterSchemaMB(
        username="unverified_student",
        email="unverified@example.com",
        password="StrongPassword123!",
        first_name="Ahmed",
        last_name="Ali"
    )

    user = service.register_userMB(user_data)

    assert user.is_verified is False

    with pytest.raises(InvalidCredentialsErrorMB) as exc_info:
        service.authenticate_userMB(
            email=user.email,
            password="StrongPassword123!"
        )

    assert str(exc_info.value) == "Email verification is required"
    assert user.failed_login_attempts == 0

def test_account_locked_after_maximum_failed_attempts(
    auth_service,
    auth_user,
):

    for attempt in range(auth_service.MAX_FAILED_ATTEMPTS):

        with pytest.raises(InvalidCredentialsErrorMB):

            auth_service.authenticate_userMB(
                email=auth_user.email,
                password="WrongPassword123!",
            )

    assert auth_user.failed_login_attempts == 5
    assert auth_user.is_locked is True
    assert auth_user.locked_until is not None


def test_locked_account_rejects_login(
    auth_service,
    auth_user,
):

    auth_user.is_locked = True
    auth_user.locked_until = (
        datetime.now(timezone.utc) + timedelta(minutes=10)
    )

    with pytest.raises(LockedUserAccountErrorMB):

        auth_service.authenticate_userMB(
            email=auth_user.email,
            password="StrongPassword123!",
        )


def test_expired_account_lock_is_removed(
    auth_service,
    auth_user,
):

    auth_user.is_locked = True
    auth_user.locked_until = (
        datetime.now(timezone.utc) - timedelta(minutes=1)
    )
    auth_user.failed_login_attempts = 5

    user = auth_service.authenticate_userMB(
        email=auth_user.email,
        password="StrongPassword123!",
    )

    assert user.is_locked is False
    assert user.locked_until is None
    assert user.failed_login_attempts == 0



def test_successful_login_resets_failed_attempts(
    auth_service,
    auth_user,
):

    auth_user.failed_login_attempts = 3

    user = auth_service.authenticate_userMB(
        email=auth_user.email,
        password="StrongPassword123!",
    )

    assert user.failed_login_attempts == 0
    assert user.is_locked is False


def test_validate_user_access_token_successfully(
    auth_service,
    auth_user,
):

    access_token = create_access_tokenMB(auth_user.id)

    user = auth_service.validate_user_accessMB(access_token)

    assert user.id == auth_user.id


def test_validate_user_access_with_refresh_token(
    auth_service,
    auth_user,
):

    from app_resource.core.security import create_refresh_tokenMB

    refresh_token, _ = create_refresh_tokenMB(auth_user.id)

    with pytest.raises(InvalidTokenErrorMB):

        auth_service.validate_user_accessMB(refresh_token)


def test_validate_user_access_with_nonexistent_user(
    auth_service,
):

    access_token = create_access_tokenMB(999999)

    with pytest.raises(UserNotFoundErrorMB):

        auth_service.validate_user_accessMB(access_token)


def test_validate_user_access_for_inactive_user(
    auth_service,
    auth_user,
):

    auth_user.is_active = False

    access_token = create_access_tokenMB(auth_user.id)

    with pytest.raises(InactiveUserErrorMB):

        auth_service.validate_user_accessMB(access_token)