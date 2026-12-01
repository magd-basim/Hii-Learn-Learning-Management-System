import jwt
import pytest

from datetime import datetime, timedelta, timezone

from app_resource.core.config import settings
from app_resource.core.security import (
    create_access_tokenMB,
    create_refresh_tokenMB,
    decode_access_tokenMB,
    hash_refresh_tokenMB,
    verify_refresh_tokenMB,
)
from app_resource.core.exceptions import (
    ExpiredTokenErrorMB,
    InvalidTokenErrorMB,
)


def test_create_access_token():

    token = create_access_tokenMB(1)

    payload = decode_access_tokenMB(token)

    assert payload["sub"] == "1"
    assert payload["type"] == "access"


def test_create_refresh_token():

    token, jti = create_refresh_tokenMB(1)

    payload = decode_access_tokenMB(token)

    assert payload["sub"] == "1"
    assert payload["type"] == "refresh"
    assert payload["jti"] == jti


def test_invalid_token():

    with pytest.raises(InvalidTokenErrorMB):
        decode_access_tokenMB("invalid.token.value")


def test_expired_token():

    payload = {
        "sub": "1",
        "exp": datetime.now(timezone.utc) - timedelta(minutes=1),
        "type": "access"
    }

    token = jwt.encode(
        payload,
        settings.SECRET_KEY.get_secret_value(),
        algorithm=settings.ALGORITHM
    )

    with pytest.raises(ExpiredTokenErrorMB):
        decode_access_tokenMB(token)


def test_refresh_token_hash():

    token = "sample-refresh-token"

    hashed_token = hash_refresh_tokenMB(token)

    assert verify_refresh_tokenMB(
        token,
        hashed_token
    ) is True


def test_refresh_token_wrong_hash():

    assert verify_refresh_tokenMB(
        "sample-token",
        "wrong-hash"
    ) is False
