
from datetime import datetime, timedelta, timezone

import pytest

from app_resource.models.user import UserModelMB
from app_resource.repositories.email_verification_repository import (
    EmailVerificationRepositoryMB,
)
from app_resource.repositories.password_reset_repository import (
    PasswordResetRepositoryMB,
)


@pytest.fixture
def repository_user(db_session):

    user = UserModelMB(
        username="repositoryuser",
        email="repository@example.com",
        hashed_password=None,
        first_name="Ahmed",
        last_name="Ali",
    )

    db_session.add(user)
    db_session.flush()
    db_session.refresh(user)

    return user


@pytest.fixture
def email_verification_repository(db_session):

    return EmailVerificationRepositoryMB(db_session)


@pytest.fixture
def password_reset_repository(db_session):

    return PasswordResetRepositoryMB(db_session)


def test_create_email_verification_token(
    email_verification_repository,
    repository_user,
):

    record = email_verification_repository.create_verification_tokenMB(
        user_id=repository_user.id,
        token_hash="a" * 64,
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=20),
    )

    assert record.id is not None
    assert record.user_id == repository_user.id
    assert record.token_hash == "a" * 64
    assert record.used_at is None


def test_get_email_verification_token_by_hash(
    email_verification_repository,
    repository_user,
):

    email_verification_repository.create_verification_tokenMB(
        user_id=repository_user.id,
        token_hash="b" * 64,
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=20),
    )

    record = (
        email_verification_repository
        .get_verification_token_by_hashMB("b" * 64)
    )

    assert record is not None
    assert record.token_hash == "b" * 64


def test_mark_email_verification_token_as_used(
    email_verification_repository,
    repository_user,
):

    record = email_verification_repository.create_verification_tokenMB(
        user_id=repository_user.id,
        token_hash="c" * 64,
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=20),
    )

    updated_record = (
        email_verification_repository
        .mark_verification_token_as_usedMB(record)
    )

    assert updated_record.used_at is not None


def test_revoke_user_email_verification_tokens(
    email_verification_repository,
    repository_user,
):

    email_verification_repository.create_verification_tokenMB(
        user_id=repository_user.id,
        token_hash="d" * 64,
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=20),
    )

    email_verification_repository.revoke_user_verification_tokensMB(
        repository_user.id
    )

    email_verification_repository.db.flush()

    record = (
        email_verification_repository
        .get_verification_token_by_hashMB("d" * 64)
    )

    assert record.used_at is not None


def test_delete_expired_email_verification_tokens(
    email_verification_repository,
    repository_user,
):

    email_verification_repository.create_verification_tokenMB(
        user_id=repository_user.id,
        token_hash="e" * 64,
        expires_at=datetime.now(timezone.utc) - timedelta(minutes=10),
    )

    email_verification_repository.create_verification_tokenMB(
        user_id=repository_user.id,
        token_hash="f" * 64,
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=10),
    )

    deleted_count = (
        email_verification_repository
        .delete_expired_verification_tokensMB(
            datetime.now(timezone.utc)
        )
    )

    assert deleted_count == 1

    remaining_record = (
        email_verification_repository
        .get_verification_token_by_hashMB("f" * 64)
    )

    assert remaining_record is not None

    deleted_record = (
        email_verification_repository
        .get_verification_token_by_hashMB("e" * 64)
    )

    assert deleted_record is None


def test_create_password_reset_token(
    password_reset_repository,
    repository_user,
):

    record = password_reset_repository.create_password_reset_tokenMB(
        user_id=repository_user.id,
        token_hash="g" * 64,
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=20),
    )

    assert record.id is not None
    assert record.user_id == repository_user.id
    assert record.token_hash == "g" * 64
    assert record.used_at is None


def test_get_password_reset_token(
    password_reset_repository,
    repository_user,
):

    password_reset_repository.create_password_reset_tokenMB(
        user_id=repository_user.id,
        token_hash="h" * 64,
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=20),
    )

    record = (
        password_reset_repository
        .get_password_reset_tokenMB("h" * 64)
    )

    assert record is not None
    assert record.token_hash == "h" * 64


def test_mark_password_reset_token_as_used(
    password_reset_repository,
    repository_user,
):

    record = password_reset_repository.create_password_reset_tokenMB(
        user_id=repository_user.id,
        token_hash="i" * 64,
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=20),
    )

    updated_record = (
        password_reset_repository
        .mark_password_reset_token_as_usedMB(record)
    )

    assert updated_record.used_at is not None


def test_revoke_user_password_reset_tokens(
    password_reset_repository,
    repository_user,
):

    password_reset_repository.create_password_reset_tokenMB(
        user_id=repository_user.id,
        token_hash="j" * 64,
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=20),
    )

    password_reset_repository.revoke_user_password_reset_tokensMB(
        repository_user.id
    )

    password_reset_repository.db.flush()

    record = (
        password_reset_repository
        .get_password_reset_tokenMB("j" * 64)
    )

    assert record.used_at is not None


def test_delete_expired_password_reset_tokens(
    password_reset_repository,
    repository_user,
):

    password_reset_repository.create_password_reset_tokenMB(
        user_id=repository_user.id,
        token_hash="k" * 64,
        expires_at=datetime.now(timezone.utc) - timedelta(minutes=10),
    )

    password_reset_repository.create_password_reset_tokenMB(
        user_id=repository_user.id,
        token_hash="l" * 64,
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=10),
    )

    deleted_count = (
        password_reset_repository
        .delete_expired_password_reset_tokensMB(
            datetime.now(timezone.utc)
        )
    )

    assert deleted_count == 1

    remaining_record = (
        password_reset_repository
        .get_password_reset_tokenMB("l" * 64)
    )

    assert remaining_record is not None

    deleted_record = (
        password_reset_repository
        .get_password_reset_tokenMB("k" * 64)
    )

    assert deleted_record is None