import hashlib
import hmac
import uuid
import jwt

from datetime import datetime, timedelta, timezone

from pwdlib import PasswordHash
from jwt.exceptions import (
    ExpiredSignatureError,
    InvalidTokenError as JWTInvalidTokenError,
)

from app_resource.core.config import settings
from app_resource.core.exceptions import (
    ExpiredTokenErrorMB,
    InvalidTokenErrorMB,
)


password_hash = PasswordHash.recommended()


def hash_passwordMB(password: str) -> str:

    return password_hash.hash(password)


def verify_passwordMB(
    plain_password: str,
    hashed_password: str,
) -> bool:

    return password_hash.verify(
        plain_password,
        hashed_password,
    )


def create_access_tokenMB(
    user_id: int,
    session_id: str | None = None,
) -> str:

    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        ),
        "type": "access",
        "jti": str(uuid.uuid4()),
    }

    if session_id:
        payload["sid"] = session_id

    return jwt.encode(
        payload,
        settings.SECRET_KEY.get_secret_value(),
        algorithm=settings.ALGORITHM,
    )


def create_refresh_tokenMB(
    user_id: int,
    session_id: str | None = None,
    token_family_id: str | None = None,
) -> tuple[str, str]:

    now = datetime.now(timezone.utc)
    jti = str(uuid.uuid4())

    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        ),
        "type": "refresh",
        "jti": jti,
    }

    if session_id:
        payload["sid"] = session_id

    if token_family_id:
        payload["family_id"] = token_family_id

    token = jwt.encode(
        payload,
        settings.SECRET_KEY.get_secret_value(),
        algorithm=settings.ALGORITHM,
    )

    return token, jti


def decode_access_tokenMB(token: str) -> dict:

    try:
        return jwt.decode(
            token,
            settings.SECRET_KEY.get_secret_value(),
            algorithms=[settings.ALGORITHM],
        )

    except ExpiredSignatureError:
        raise ExpiredTokenErrorMB("Token has expired")

    except JWTInvalidTokenError:
        raise InvalidTokenErrorMB("Invalid token")


def hash_refresh_tokenMB(token: str) -> str:

    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()


def verify_refresh_tokenMB(
    token: str,
    stored_hash: str,
) -> bool:

    return hmac.compare_digest(
        hash_refresh_tokenMB(token),
        stored_hash,
    )