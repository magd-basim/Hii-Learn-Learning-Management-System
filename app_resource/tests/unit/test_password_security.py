
from app_resource.core.security import (
    hash_passwordMB,
    verify_passwordMB,
)


def test_hash_password():

    password = "StrongPassword123!"

    hashed_password = hash_passwordMB(password)

    assert hashed_password != password


def test_verify_correct_password():

    password = "StrongPassword123!"

    hashed_password = hash_passwordMB(password)

    assert verify_passwordMB(
        password,
        hashed_password
    ) is True


def test_verify_incorrect_password():

    hashed_password = hash_passwordMB(
        "StrongPassword123!"
    )

    assert verify_passwordMB(
        "WrongPassword123!",
        hashed_password
    ) is False


def test_password_hashes_are_different():

    password = "StrongPassword123!"

    first_hash = hash_passwordMB(password)
    second_hash = hash_passwordMB(password)

    assert first_hash != second_hash
